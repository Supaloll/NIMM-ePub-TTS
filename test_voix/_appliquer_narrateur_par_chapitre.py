# -*- coding: utf-8 -*-
"""APPLIQUER LES VERDICTS « QUI RACONTE CE CHAPITRE ? » (14/12/2026).

ETAPE 2, GRATUITE. L'etape 1 est la passe IA (`_PAYANT_narrateur_par_chapitre.py`)
qui ecrit ses reponses dans `test_voix/narrateur_par_chapitre_*.json`. Ce script
prend ce fichier et ecrit la table `pov_narrateurs` (voir `modules/pov.py`) :

    chapter_index | narrateur                  | source | preuve
    2             | Anne Collodi               | ia     | « Le recit est a la 1re... »
    1             | externe                    | ia     | ...

`externe` veut dire : le narrateur du LIVRE (celui du menu), pas un personnage.
Les verdicts « incertain » ne sont PAS ecrits : on ne decide pas a leur place.

`--impose <chapitre>=<valeur>` corrige un verdict avant de l'ecrire (decision
humaine, source `humain`) -- c'est ainsi qu'on a tranche le chapitre 25 de
*Terrienne* (chapitre mixte : narration a la 3e personne, journal d'Anne deja
attribue a Anne) : `--impose 25=externe`.

GARDE-FOU : sans `--ecrire`, il n'ecrit RIEN (simulation). Avec, il fait une
COPIE DATEE de la base avant, puis relit la table apres.

Usage :
    python test_voix/_appliquer_narrateur_par_chapitre.py --verifier
    python test_voix/_appliquer_narrateur_par_chapitre.py --ecrire
    python test_voix/_appliquer_narrateur_par_chapitre.py --ecrire --impose 25=externe
"""

import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

RACINE = Path(__file__).resolve().parent.parent
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from modules.pov import (NARRATEUR_EXTERNE, enregistrer_narrateur,      # noqa: E402
                         est_externe, narrateurs_du_livre)

BASE = RACINE / 'data' / 'nimm_epub.db'
DOSSIER = Path(__file__).resolve().parent
LARGEUR = 78


def _arguments():
    options = {'fichier': None, 'ecrire': '--ecrire' in sys.argv,
               'imposes': {}}
    for position, argument in enumerate(sys.argv):
        suivant = sys.argv[position + 1] if position + 1 < len(sys.argv) else ''
        if argument == '--fichier':
            options['fichier'] = suivant
        elif argument == '--impose':
            # « 25=externe » ou « 12=Anne Collodi » : un chapitre, une valeur.
            if '=' not in suivant:
                raise SystemExit('--impose attend <chapitre>=<valeur>')
            chapitre, valeur = suivant.split('=', 1)
            try:
                options['imposes'][str(int(chapitre))] = valeur.strip()
            except ValueError:
                raise SystemExit('--impose : le chapitre doit etre un numero')
    return options


def _fichier(options):
    if options['fichier']:
        return Path(options['fichier'])
    fichiers = sorted(DOSSIER.glob('narrateur_par_chapitre_*_*.json'),
                      key=lambda chemin: chemin.stat().st_mtime)
    return fichiers[-1] if fichiers else None


def _lignes(donnees, imposes):
    """Les lignes a ecrire : (chapitre, narrateur, source, preuve)."""
    lignes, ecartes = [], []
    for chapitre in donnees.get('chapitres') or []:
        index = int(chapitre['index'])
        verdict = (chapitre.get('verdict') or '').strip()
        nom = (chapitre.get('nom') or '').strip()
        source = 'ia'
        preuve = (chapitre.get('pourquoi') or '').strip()[:300]
        if str(index) in imposes:
            nom = imposes[str(index)]
            verdict = 'externe' if est_externe(nom) else 'personnage'
            source = 'humain'
            preuve = ('impose par Laurent le 14/12/2026 (verdict de la passe :'
                      ' %s)' % ((chapitre.get('verdict') or '?') + ' / '
                                + (chapitre.get('nom') or 'sans nom')).strip())
        if verdict == 'personnage':
            if not nom:
                ecartes.append((index, 'personnage sans nom'))
                continue
            lignes.append((index, nom, source, preuve))
        elif verdict == 'externe':
            lignes.append((index, NARRATEUR_EXTERNE, source, preuve))
        else:
            ecartes.append((index, verdict or '(vide)'))
    return lignes, ecartes


def main():
    options = _arguments()
    fichier = _fichier(options)
    if fichier is None or not fichier.exists():
        print('AUCUN fichier de verdicts (test_voix/narrateur_par_chapitre_*.json)')
        return 2
    donnees = json.loads(fichier.read_text(encoding='utf-8'))
    livre, titre = donnees['livre'], donnees['titre']
    lignes, ecartes = _lignes(donnees, options['imposes'])

    conn = sqlite3.connect('file:' + BASE.as_posix() + '?mode=ro', uri=True)
    casting = {nom for (nom,) in conn.execute(
        'SELECT character_name FROM voices WHERE book_id = ?', (livre,))}
    conn.close()

    print('=' * LARGEUR)
    print(' APPLIQUER LES VERDICTS « QUI RACONTE CE CHAPITRE ? »')
    print('=' * LARGEUR)
    print('  fichier : %s' % fichier.name)
    print('  livre   : %s (id %s), %d chapitres examines'
          % (titre, livre, len(donnees.get('chapitres') or [])))
    print('  a ecrire : %d designation(s), %d ecartee(s)'
          % (len(lignes), len(ecartes)))
    if options['imposes']:
        print('  impose  : %s' % ', '.join(
            '%s=%s' % (chapitre, valeur)
            for chapitre, valeur in sorted(options['imposes'].items())))
    print('')
    print('  ch | narrateur            | source | titre')
    print('  ' + '-' * 68)
    titres = {int(c['index']): (c.get('titre') or '')
              for c in donnees.get('chapitres') or []}
    absents = 0
    for index, nom, source, _preuve in lignes:
        marque = ''
        if source == 'humain':
            marque = ' (impose)'
        elif not est_externe(nom) and nom not in casting:
            marque = '  ABSENT DU CASTING'
            absents += 1
        print('  %3d| %-20s | %-6s | %s%s'
              % (index, nom[:20], source, titres.get(index, '')[:24], marque))
    if ecartes:
        print('')
        print('  NON ECRITS (on ne decide pas a leur place) :')
        for index, raison in ecartes:
            print('     ch %3d : %s' % (index, raison))
    if absents:
        print('')
        print('  ATTENTION : %d nom(s) absent(s) du casting -- ces chapitres'
              ' resteront au narrateur du livre, et la page le DIRA.' % absents)

    if not options['ecrire']:
        print('')
        print('  SIMULATION : rien n est ecrit. (pour ecrire : --ecrire)')
        print('=' * LARGEUR)
        return 0

    copie = BASE.with_name(BASE.name + '.bak_avant_narrateurs_chapitre_'
                           + datetime.now().strftime('%Y%m%d_%H%M'))
    source = sqlite3.connect(str(BASE))
    cible = sqlite3.connect(str(copie))
    with cible:
        source.backup(cible)
    cible.close()
    source.close()
    print('')
    print('  copie datee AVANT d ecrire : %s' % copie.name)

    conn = sqlite3.connect(str(BASE))
    conn.execute('PRAGMA busy_timeout = 20000')
    # L'ECRITURE passe par `modules/pov.py` (`enregistrer_narrateur`), comme le
    # casting : une seule definition de l'insertion (14/12/2026).
    for index, nom, source_nom, preuve in lignes:
        enregistrer_narrateur(conn, livre, index, nom, source_nom, preuve)
    conn.commit()
    relu = narrateurs_du_livre(conn, int(livre))
    conn.close()
    print('  ecrit : %d designation(s). relecture : %d ligne(s) en base'
          % (len(lignes), len(relu)))
    print('  RETOUR ARRIERE : recopier %s sur data/%s' % (copie.name, BASE.name))
    print('  A FAIRE COTE LECTEUR : relancer NIMM ePub, puis allumer'
          ' « Narrateur : par chapitre » sur ce livre.')
    print('=' * LARGEUR)
    return 0


if __name__ == '__main__':
    sys.exit(main())
