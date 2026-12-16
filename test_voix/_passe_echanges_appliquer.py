# -*- coding: utf-8 -*-
"""PASSE ECHANGES -- etape 3 : APPLIQUER les corrections (GRATUIT, ecrit en base).

Prend le fichier de resultat de `_PAYANT_passe_echanges.py` (le plus recent par
defaut) et ecrit ses corrections dans `speaker_attribution`, par le geste
complet de `modules/corrections.py` :

    corriger_phrase()  ->  le locuteur change, le compte de repliques du
                           personnage est recalcule, et la correction est
                           gardee dans le journal `corrections_locuteur`
                           (source « ia », note « passe echanges »).

Ce que l'on applique : UNIQUEMENT les phrases dont le locuteur change (le
fichier ne porte que celles-la ; les autres ont ete confirmees par le modele,
elles ne bougent pas).

GARDE-FOUS :
  - sans `--ecrire`, c'est une SIMULATION : rien n'est ecrit ;
  - copie datee de la base AVANT d'ecrire ;
  - si la base ne porte plus le locuteur que le fichier a vu (« avant »), la
    ligne est SIGNALEE et NON ecrite : le fichier est peut-etre perime ;
  - on peut relancer dix fois : une phrase deja corrigee ne l'est plus.

Usage :
    python test_voix/_passe_echanges_appliquer.py
    python test_voix/_passe_echanges_appliquer.py --ecrire
    python test_voix/_passe_echanges_appliquer.py --fichier <nom>.json
"""

import json
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

from modules import corrections                                # noqa: E402

BASE = RACINE / 'data' / 'nimm_epub.db'
DOSSIER = RACINE / 'test_voix'
LARGEUR = 78


def _arguments():
    options = {'ecrire': '--ecrire' in sys.argv, 'fichier': None}
    for position, argument in enumerate(sys.argv):
        suivant = sys.argv[position + 1] if position + 1 < len(sys.argv) else ''
        if argument == '--fichier':
            options['fichier'] = suivant
    return options


def main():
    options = _arguments()
    if options['fichier']:
        fichier = DOSSIER / options['fichier']
    else:
        trouves = sorted(DOSSIER.glob('passe_echanges_*.json'))
        if not trouves:
            print('aucun fichier passe_echanges_*.json dans test_voix/')
            return 2
        fichier = trouves[-1]
    donnees = json.loads(fichier.read_text(encoding='utf-8'))
    livre = donnees['livre']
    lignes = [(r['chapitre'], c['id'], c['avant'], c['apres'])
              for r in donnees.get('resultats', []) for c in r.get('changements', [])]

    print('=' * LARGEUR)
    print(' PASSE ECHANGES -- appliquer les corrections')
    print('=' * LARGEUR)
    print('  fichier : %s' % fichier.name)
    print('  livre   : %s (id %d)' % (donnees.get('titre'), livre))
    print('  corrections : %d' % len(lignes))
    print('')
    for chapitre, idx, avant, apres in lignes:
        print('   ch.%-3d #%-4d  %-22s -> %-22s' % (chapitre, idx, avant, apres))
    print('')

    conn = sqlite3.connect(str(BASE))
    conn.execute('PRAGMA busy_timeout = 20000')
    a_ecrire, perimees = [], []
    for chapitre, idx, avant, apres in lignes:
        ligne = conn.execute(
            'SELECT speaker FROM speaker_attribution WHERE book_id = ? '
            'AND chapter_index = ? AND sentence_idx = ?',
            (livre, chapitre, idx)).fetchone()
        actuel = ligne[0] if ligne else None
        if actuel == apres:
            continue                       # deja appliquee (relance)
        if actuel != avant:
            perimees.append((chapitre, idx, avant, actuel, apres))
            continue
        a_ecrire.append((chapitre, idx, avant, apres))

    if perimees:
        print('  ATTENTION -- %d phrase(s) ne portent PLUS le locuteur attendu'
              ' (fichier perime ?) -- NON ecrites :' % len(perimees))
        for chapitre, idx, avant, actuel, apres in perimees:
            print('     ch.%-3d #%-4d  fichier=%s  base=%s  attendu=%s'
                  % (chapitre, idx, avant, actuel, apres))
        print('')
    print('  a ecrire : %d   deja faites : %d   perimees : %d'
          % (len(a_ecrire), len(lignes) - len(a_ecrire) - len(perimees),
             len(perimees)))
    print('')

    if not options['ecrire']:
        print('  SIMULATION : rien n a ete ecrit. Pour appliquer : --ecrire')
        print('=' * LARGEUR)
        conn.close()
        return 0

    if not a_ecrire:
        print('  RIEN A ECRIRE.')
        print('=' * LARGEUR)
        conn.close()
        return 0

    copie = BASE.with_name(BASE.name + '.bak_avant_passe_echanges_'
                           + datetime.now().strftime('%Y%m%d_%H%M'))
    shutil.copy2(str(BASE), str(copie))
    print('  copie datee AVANT d ecrire : %s' % copie.name)

    ecrits = 0
    for chapitre, idx, avant, apres in a_ecrire:
        if corrections.corriger_phrase(
                conn, livre, chapitre, idx, apres, source='ia',
                note='passe echanges (gemini, %s)' % donnees.get('date', '')[:10]):
            ecrits += 1
    print('  ecrit : %d correction(s)' % ecrits)

    # Controle apres ecriture : chaque phrase doit porter le locuteur attendu.
    restes = 0
    for chapitre, idx, _avant, apres in a_ecrire:
        ligne = conn.execute(
            'SELECT speaker FROM speaker_attribution WHERE book_id = ? '
            'AND chapter_index = ? AND sentence_idx = ?',
            (livre, chapitre, idx)).fetchone()
        if not ligne or ligne[0] != apres:
            restes += 1
    conn.close()
    print('  controle apres : %d phrase(s) a verifier' % restes)
    print('')
    print('  A FAIRE : recharger la page (Ctrl+F5), rouvrir le chapitre 2 de')
    print('  Terrienne et ECOUTER l\'echange (phrases 286-321).')
    print('  RETOUR ARRIERE : recopier la copie datee sur data/nimm_epub.db')
    print('=' * LARGEUR)
    return 0


if __name__ == '__main__':
    sys.exit(main())
