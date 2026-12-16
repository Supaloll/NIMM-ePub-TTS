# -*- coding: utf-8 -*-
"""LES MORCEAUX DE PHRASE : la batterie de controle.

Ce que ce test protege. Une decision de morceau change QUI LIT une partie de
phrase : si elle est fausse, ou si une decision annulee reste active, Laurent
entend la mauvaise voix sur un bout de texte. Les controles portent donc sur :

  - les refus (intervalle vide, inverse, hors du texte, locuteur vide) ;
  - la lecture d'un chapitre (les intervalles, dans l'ordre) ;
  - la DERNIERE decision qui gagne, jamais l'ancienne ;
  - `oublier` qui rend le morceau au locuteur de la phrase (sans effacer l'essai) ;
  - `main.py` qui cree la table au demarrage.

Base JETABLE : la base du projet n'est jamais touchee.

Usage : python test_voix/test_morceaux.py
"""
import sqlite3
import sys
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

from modules import morceaux  # noqa: E402

ECHECS = 0
PHRASE = '\u2014 Aa arhh\u2026, fit Virgil, bouche ouverte.'


def verifier(attendu, obtenu, quoi):
    global ECHECS
    if attendu == obtenu:
        print('  OK    %-44s %s' % (quoi, obtenu))
    else:
        print('  ECHEC %-44s attendu : %s   obtenu : %s'
              % (quoi, attendu, obtenu))
        ECHECS += 1


def _refus(quoi, appel):
    """Un appel qui DOIT lever ValueError."""
    try:
        appel()
        verifier('refus', 'accepte', quoi)
    except ValueError:
        verifier('refus', 'refus', quoi)


def main():
    print('LES MORCEAUX DE PHRASE')
    print('')
    with tempfile.TemporaryDirectory() as dossier:
        conn = sqlite3.connect(str(Path(dossier) / 'essai.db'))

        print('LA TABLE')
        morceaux.assurer_table(conn)
        morceaux.assurer_table(conn)     # idempotence
        tables = [r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'")]
        verifier(True, 'sentence_parts' in tables, 'la table existe')
        colonnes = [r[1] for r in conn.execute(
            'PRAGMA table_info(sentence_parts)')]
        for nom in ('debut', 'fin', 'locuteur', 'texte', 'source', 'date'):
            verifier(True, nom in colonnes, 'elle a la colonne %s' % nom)
        print('')

        print('REFUS')
        _refus('locuteur vide',
               lambda: morceaux.enregistrer(conn, 7, 3, 12, 10, 23, ''))
        _refus('source inconnue',
               lambda: morceaux.enregistrer(conn, 7, 3, 12, 10, 23, 'narration',
                                            source='devinee'))
        _refus('intervalle vide',
               lambda: morceaux.enregistrer(conn, 7, 3, 12, 10, 10, 'narration'))
        _refus('intervalle inverse',
               lambda: morceaux.enregistrer(conn, 7, 3, 12, 23, 10, 'narration'))
        _refus('hors du texte',
               lambda: morceaux.enregistrer(conn, 7, 3, 12, 10, 999,
                                            'narration', texte=PHRASE))
        print('')

        print('UNE DECISION')
        identifiant = morceaux.enregistrer(
            conn, 7, 3, 12, 23, 38, 'narration', texte=PHRASE, source='ia',
            note='queue apres l incise')
        verifier(True, identifiant is not None, 'la decision est enregistree')
        verifier({12: [(23, 38, 'narration')]}, morceaux.pour_chapitre(conn, 7, 3),
                 'le chapitre rend la decision')
        verifier([(23, 38, 'narration')],
                 morceaux.pour_phrase(conn, 7, 3, 12), 'la phrase aussi')
        verifier([], morceaux.pour_phrase(conn, 7, 3, 13),
                 "une autre phrase n a rien")
        print('')

        print('LA DERNIERE DECISION GAGNE')
        morceaux.enregistrer(conn, 7, 3, 12, 23, 38, 'Virgil', texte=PHRASE)
        verifier({12: [(23, 38, 'Virgil')]},
                 morceaux.pour_chapitre(conn, 7, 3),
                 'la plus recente remplace l ancienne')
        verifier(2, morceaux.compter(conn, 7),
                 'les DEUX essais restent au journal')
        print('')

        print('DEUX MORCEAUX DANS LA MEME PHRASE')
        morceaux.enregistrer(conn, 7, 3, 12, 0, 10, 'Virgil', texte=PHRASE)
        verifier({12: [(0, 10, 'Virgil'), (23, 38, 'Virgil')]},
                 morceaux.pour_chapitre(conn, 7, 3),
                 'les deux intervalles, dans l ordre')
        print('')

        print('ANNULER')
        morceaux.oublier(conn, 7, 3, 12, 23, 38)
        verifier({12: [(0, 10, 'Virgil')]}, morceaux.pour_chapitre(conn, 7, 3),
                 'le morceau annule n est plus lu')
        verifier(4, morceaux.compter(conn, 7),
                 "l essai reste au journal (rien n est efface)")
        verifier(4, len(morceaux.lister(conn, 7)), 'lister() le livre')
        conn.close()

    print('')
    print('LE BRANCHEMENT AU DEMARRAGE')
    source = (RACINE / 'main.py').read_text(encoding='utf-8')
    verifier(True, 'memoire_morceaux.assurer_table(conn)' in source,
             'main.py cree la table au demarrage')
    print('')
    print('TOUT EST OK' if ECHECS == 0
          else '%d VERIFICATION(S) EN ECHEC' % ECHECS)
    return 0 if ECHECS == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
