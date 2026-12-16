# -*- coding: utf-8 -*-
"""MESURER UN RE-CAST : archiver l'etat AVANT, puis comparer AVANT / APRES.

POURQUOI (15/12/2026, demande de Laurent au moment du re-cast de *Terrienne*) :
« on aurait de quoi comparer le avant apres ». Le re-cast refait toute
l'attribution d'un livre -- sans photo de l'etat d'avant, la comparaison est
perdue. Cet outil prend donc une PHOTO (lecture seule) des tables utiles, puis
dit ce qui a change :

  - les phrases dont le LOCUTEUR change (et dans quel sens : recit -> personnage,
    personnage -> recit, personnage A -> personnage B) ;
  - les personnages apparus / disparus, et ceux qui ont change de VOIX ;
  - les designations de narration (`pov_narrateurs`) -- elles ne doivent PAS
    changer. Photo et rapport vivent dans `test_voix/recaste_<livre>_<titre>/`.

Usage :
    python test_voix/_mesurer_recaste.py --livre 44 --archiver avant
    python test_voix/_mesurer_recaste.py --livre 44 --archiver apres
    python test_voix/_mesurer_recaste.py --livre 44 --comparer
"""

import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

RACINE = Path(__file__).resolve().parent.parent
BASE = RACINE / 'data' / 'nimm_epub.db'
DOSSIER = Path(__file__).resolve().parent
LARGEUR = 78


def _arguments():
    options = {'livre': 44, 'archiver': '', 'comparer': '--comparer' in sys.argv}
    for position, argument in enumerate(sys.argv):
        suivant = sys.argv[position + 1] if position + 1 < len(sys.argv) else ''
        if argument == '--livre':
            options['livre'] = int(suivant)
        elif argument == '--archiver':
            options['archiver'] = suivant
    return options


def _connexion():
    conn = sqlite3.connect('file:' + BASE.as_posix() + '?mode=ro', uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _dossier(livre, titre):
    propre = ''.join(c for c in (titre or '')
                     if c.isalnum() or c in ' _-').strip().replace(' ', '_')
    chemin = DOSSIER / ('recaste_%d_%s' % (livre, propre[:20]))
    chemin.mkdir(exist_ok=True)
    return chemin


def _photo(livre):
    conn = _connexion()
    livre_row = conn.execute(
        'SELECT title, cast_status, saga, narrator_voice, '
        'COALESCE(narrateur_par_chapitre, 0) AS npc, '
        'COALESCE(decoupe_dialogue, 0) AS dd, COALESCE(decoupe_recolle, 0) AS dr '
        'FROM books WHERE id = ?', (livre,)).fetchone()
    photo = {
        'livre': livre,
        'titre': livre_row['title'],
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'cast_status': livre_row['cast_status'],
        'narrator_voice': livre_row['narrator_voice'],
        'narrateur_par_chapitre': livre_row['npc'],
        'decoupe_dialogue': livre_row['dd'], 'decoupe_recolle': livre_row['dr'],
        'voices': [
            {'nom': l['character_name'], 'voix': l['voice_id'],
             'pitch': l['pitch'], 'rate': l['rate'], 'genre': l['genre'],
             'repliques': l['line_count']}
            for l in conn.execute(
                'SELECT character_name, voice_id, pitch, rate, genre, line_count '
                'FROM voices WHERE book_id = ? ORDER BY character_name',
                (livre,))],
        'attributions': {
            '%d:%d' % (l[0], l[1]): l[2] for l in conn.execute(
                'SELECT chapter_index, sentence_idx, speaker '
                'FROM speaker_attribution WHERE book_id = ?', (livre,))},
        'fiche': [{'nom': l['character_name'], 'genre': l['genre'],
                   'age': l['age']}
                  for l in conn.execute(
                      'SELECT character_name, genre, age FROM cast_fiche '
                      'WHERE book_id = ?', (livre,))]
        if conn.execute("SELECT name FROM sqlite_master WHERE type='table' "
                        "AND name='cast_fiche'").fetchone() else [],
        'aliases': [[l[0], l[1]] for l in conn.execute(
            'SELECT alias_name, canonical_name FROM character_aliases '
            'WHERE book_id = ?', (livre,))],
        'narrateurs': {str(l[0]): {'narrateur': l[1], 'source': l[2]}
                       for l in conn.execute(
                           'SELECT chapter_index, narrateur, source '
                           'FROM pov_narrateurs WHERE book_id = ?', (livre,))}
        if conn.execute("SELECT name FROM sqlite_master WHERE type='table' "
                        "AND name='pov_narrateurs'").fetchone() else {},
    }
    conn.close()
    return photo


def _archiver(options):
    photo = _photo(options['livre'])
    dossier = _dossier(options['livre'], photo['titre'])
    if options['archiver'] not in ('avant', 'apres'):
        print('  --archiver attend « avant » ou « apres ».')
        return 2
    fichier = dossier / ('%s.json' % options['archiver'])
    fichier.write_text(json.dumps(photo, ensure_ascii=False, indent=1),
                       encoding='utf-8')
    print('PHOTO « %s » enregistree : %s' % (options['archiver'].upper(),
                                              fichier.relative_to(RACINE)))
    print('   %s -- %d phrases attribuees, %d personnage(s), %d designation(s)'
          % (photo['date'], len(photo['attributions']), len(photo['voices']),
             len(photo['narrateurs'])))
    return 0


def _comparer(options):
    dossiers = sorted(DOSSIER.glob('recaste_%d_*' % options['livre']))
    if not dossiers:
        print('  Aucune photo pour le livre %d (lancer --archiver avant).'
              % options['livre'])
        return 2
    dossier = dossiers[-1]
    chemin_avant, chemin_apres = dossier / 'avant.json', dossier / 'apres.json'
    if not chemin_avant.exists() or not chemin_apres.exists():
        print('  Il faut les DEUX photos : avant.json et apres.json dans %s'
              % dossier.name)
        return 2
    avant = json.loads(chemin_avant.read_text(encoding='utf-8'))
    apres = json.loads(chemin_apres.read_text(encoding='utf-8'))
    a_av, a_ap = avant['attributions'], apres['attributions']

    sortie = []
    dire = sortie.append
    dire('=' * LARGEUR)
    dire(' RE-CAST : %s (livre %s) -- AVANT / APRES'
         % (avant.get('titre'), options['livre']))
    dire('=' * LARGEUR)
    dire('  avant : %s -- %d phrase(s) attribuee(s), %d personnage(s)'
         % (avant['date'], len(a_av), len(avant['voices'])))
    dire('  apres : %s -- %d phrase(s) attribuee(s), %d personnage(s)'
         % (apres['date'], len(a_ap), len(apres['voices'])))
    dire('')

    # 1) Les phrases qui changent de locuteur, par nature de changement.
    identiques, changes = 0, 0
    vers_personnage, vers_narration, autre_personnage = [], [], []
    par_chapitre = {}
    for cle in set(a_av) | set(a_ap):
        old, new = a_av.get(cle), a_ap.get(cle)
        if old == new:
            identiques += 1
            continue
        changes += 1
        chapitre = cle.split(':')[0]
        par_chapitre[chapitre] = par_chapitre.get(chapitre, 0) + 1
        if old in (None, 'narration') and new not in (None, 'narration'):
            vers_personnage.append((cle, old, new))
        elif new in (None, 'narration') and old not in (None, 'narration'):
            vers_narration.append((cle, old, new))
        elif old != 'narration' and new != 'narration':
            autre_personnage.append((cle, old, new))
    total = identiques + changes
    dire(' 1) LES PHRASES QUI CHANGENT DE LOCUTEUR')
    dire('    %d phrase(s) sur %d (%.1f%%) gardent leur locuteur ; %d changent'
         % (identiques, total, 100.0 * identiques / total if total else 0,
            changes))
    dire('    - recit -> personnage   : %d' % len(vers_personnage))
    dire('    - personnage -> recit   : %d' % len(vers_narration))
    dire('    - personnage -> autre   : %d' % len(autre_personnage))
    for titre, liste in (('RECIT -> PERSONNAGE', vers_personnage),
                         ('PERSONNAGE -> RECIT', vers_narration),
                         ('PERSONNAGE -> AUTRE PERSONNAGE', autre_personnage)):
        if not liste:
            continue
        compte = {}
        for _cle, old, new in liste:
            compte[(old, new)] = compte.get((old, new), 0) + 1
        dire('')
        dire('    %s (les 10 plus frequents) :' % titre)
        for (old, new), nombre in sorted(compte.items(),
                                         key=lambda item: -item[1])[:10]:
            dire('      %-26s -> %-26s : %d' % (str(old)[:26], str(new)[:26],
                                                nombre))
    dire('')

    # 2) Par chapitre.
    dire(' 2) OU LES CHANGEMENTS (chapitres concernes)')
    if not par_chapitre:
        dire('    aucun changement')
    for chapitre, nombre in sorted(par_chapitre.items(),
                                   key=lambda item: int(item[0])):
        dire('    chapitre %3s : %4d phrase(s) changee(s)' % (chapitre, nombre))
    dire('')
    return _comparer_suite(options, dossier, avant, apres, sortie)


def _comparer_suite(options, dossier, avant, apres, sortie):
    """Sections 3 et 4 du rapport : les personnages, et les designations."""
    dire = sortie.append
    dire(' 3) LES PERSONNAGES ET LEURS VOIX')
    noms_av = {v['nom']: v for v in avant['voices']}
    noms_ap = {v['nom']: v for v in apres['voices']}
    apparus = sorted(set(noms_ap) - set(noms_av))
    disparus = sorted(set(noms_av) - set(noms_ap))
    dire('    personnages : %d avant, %d apres'
         % (len(noms_av), len(noms_ap)))
    dire('    apparus  (%d) : %s' % (len(apparus), ', '.join(apparus[:20])))
    dire('    disparus (%d) : %s' % (len(disparus), ', '.join(disparus[:20])))
    memes_noms = sorted(set(noms_av) & set(noms_ap))
    voix_changees = [nom for nom in memes_noms
                     if noms_av[nom]['voix'] != noms_ap[nom]['voix']]
    repliques = [(nom, noms_av[nom]['repliques'], noms_ap[nom]['repliques'])
                 for nom in memes_noms
                 if noms_av[nom]['repliques'] != noms_ap[nom]['repliques']]
    dire('    meme nom, AUTRE voix : %d' % len(voix_changees))
    for nom in voix_changees[:15]:
        dire('      %-26s %s -> %s'
             % (nom[:26], str(noms_av[nom]['voix'])[:30],
                str(noms_ap[nom]['voix'])[:30]))
    dire('    meme nom, nombre de repliques different : %d' % len(repliques))
    for nom, av, ap in sorted(repliques,
                              key=lambda item: -abs(item[2] - item[1]))[:12]:
        dire('      %-26s %5d -> %5d' % (nom[:26], av, ap))
    dire('')

    dire(' 4) LES DESIGNATIONS DE NARRATION (`pov_narrateurs`)')
    dire('    %d avant, %d apres -- %s'
         % (len(avant['narrateurs']), len(apres['narrateurs']),
            'IDENTIQUES' if avant['narrateurs'] == apres['narrateurs']
            else 'DIFFERENTES (a regarder !)'))
    dire('')
    dire('  RETOUR ARRIERE : copie datee de la base (voir BACKLOG du 15/12/2026).')
    dire('=' * LARGEUR)

    texte = '\n'.join(sortie)
    (dossier / 'RAPPORT.txt').write_text(texte, encoding='utf-8')
    print(texte)
    print('')
    print('  rapport enregistre : %s'
          % (dossier / 'RAPPORT.txt').relative_to(RACINE))
    return 0


def main():
    options = _arguments()
    if options['archiver']:
        return _archiver(options)
    if options['comparer']:
        return _comparer(options)
    print(__doc__)
    return 0


if __name__ == '__main__':
    sys.exit(main())
