# -*- coding: utf-8 -*-
"""PASSE 1 BIS -- etape 4 : APPLIQUER les decisions (GRATUIT, ecrit en base).

Prend les decisions du fichier de phrases (`_passe1bis_candidates.py`, remplies
par `_PAYANT_passe1bis_gemini.py`) et les enregistre dans `sentence_parts` :

    une queue jugee « recit » -> le morceau est confie au NARRATEUR
    une queue jugee « prononcee » -> on ne touche a rien (le personnage la lit)
    « incertain » -> rien non plus : on ne devine pas

A partir de la, le lecteur coupe la phrase aux positions enregistrees et fait
lire ce bout par le narrateur (point d'entree `.../chapter/{n}/morceaux`).

GARDE-FOUS :
  - sans `--ecrire`, c'est une SIMULATION : rien n'est ecrit ;
  - copie datee de la base AVANT d'ecrire ;
  - `decider()` n'ecrit que si la decision CHANGE : on peut relancer dix fois ;
  - retour arriere : `modules/morceaux.py`, fonction `oublier()`.

Usage :
    python test_voix/_passe1bis_appliquer.py --verifier
    python test_voix/_passe1bis_appliquer.py --ecrire
    python test_voix/_passe1bis_appliquer.py --ecrire --moteur classifieur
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

from modules import morceaux                                     # noqa: E402

BASE = RACINE / 'data' / 'nimm_epub.db'
DOSSIER = RACINE / 'test_voix'
FICHIER = sorted(DOSSIER.glob('passe1bis_*.json'))[-1]
LARGEUR = 78


def _arguments():
    options = {'ecrire': '--ecrire' in sys.argv, 'moteur': 'gemini'}
    for position, argument in enumerate(sys.argv):
        suivant = sys.argv[position + 1] if position + 1 < len(sys.argv) else ''
        if argument == '--moteur':
            options['moteur'] = suivant
    return options


def main():
    options = _arguments()
    donnees = json.loads(FICHIER.read_text(encoding='utf-8'))
    candidates = donnees['candidates']
    moteur = options['moteur']
    if moteur not in ('gemini', 'classifieur'):
        print('moteur inconnu : %s (attendu gemini ou classifieur)' % moteur)
        return 2

    a_ecrire = [c for c in candidates if c.get(moteur) == 'recit']
    print('=' * LARGEUR)
    print(' PASSE 1 BIS -- appliquer les decisions (%s)' % moteur)
    print('=' * LARGEUR)
    print('  fichier : %s' % FICHIER.name)
    print('  livre   : %s (id %d)' % (donnees['titre'], donnees['livre']))
    print('  phrases : %d   dont « recit » : %d'
          % (len(candidates), len(a_ecrire)))
    compte = {}
    for c in candidates:
        compte[c.get(moteur) or '?'] = compte.get(c.get(moteur) or '?', 0) + 1
    print('  decisions : %s' % ', '.join('%s=%d' % (k, v)
                                         for k, v in sorted(compte.items())))
    print('')
    for c in a_ecrire:
        print('  ch.%-3d #%-4d %-20s -> narrateur : %s'
              % (c['chapter'], c['idx'], c['locuteur'][:20], c['queue'][:46]))
    print('')

    if not options['ecrire']:
        print('  SIMULATION : rien n a ete ecrit. Pour appliquer : --ecrire')
        print('=' * LARGEUR)
        return 0

    copie = BASE.with_name(BASE.name + '.bak_avant_morceaux_'
                           + datetime.now().strftime('%Y%m%d_%H%M'))
    shutil.copy2(str(BASE), str(copie))
    print('  copie datee AVANT d ecrire : %s' % copie.name)

    conn = sqlite3.connect(str(BASE))
    conn.execute('PRAGMA busy_timeout = 20000')
    ecrits = 0
    for c in a_ecrire:
        if morceaux.decider(conn, c['book_id'], c['chapter'], c['idx'],
                            c['queue_debut'], c['queue_fin'], 'narration',
                            texte=c['phrase'], source='ia',
                            note='passe 1 bis (%s)' % moteur):
            ecrits += 1
    conn.commit()

    decides = morceaux.pour_chapitre(conn, donnees['livre'],
                                     a_ecrire[0]['chapter']) if a_ecrire else {}
    total = morceaux.compter(conn, donnees['livre'])
    conn.close()
    print('  ecrit : %d decision(s) nouvelle(s). Journal du livre : %d ligne(s)'
          % (ecrits, total))
    premier = a_ecrire[0]['chapter'] if a_ecrire else None
    if premier is not None:
        print('  controle chapitre %d : %s' % (premier, decides))
    print('')
    print('  A FAIRE : relancer le serveur (nouveau point d entree), puis')
    print('  recharger la page et ECOUTER le chapitre.')
    print('  RETOUR ARRIERE : modules/morceaux.py -> oublier()')
    print('=' * LARGEUR)
    return 0


if __name__ == '__main__':
    sys.exit(main())
