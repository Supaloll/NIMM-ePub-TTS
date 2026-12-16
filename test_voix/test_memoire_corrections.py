# -*- coding: utf-8 -*-
"""LA MEMOIRE DES CORRECTIONS DE LOCUTEUR : la batterie de controle.

Pourquoi ce test. Une correction d'oreille est la donnee la plus precieuse du
projet : si le journal se trompe (mauvais « avant », phrase perdue, ligne
ecrasee), on perd le travail de Laurent sans le voir. D'ou ces controles, sur une
base JETABLE (jamais celle du projet) :

  - la table se cree deux fois sans erreur (idempotence) ;
  - une correction ecrit la LECTURE et la TRACE, avec la PHRASE elle-meme ;
  - l'« avant » est bien celui d'AVANT (pas celui d'apres) ;
  - deux corrections successives laissent DEUX lignes (journal, pas etat) ;
  - corriger vers le meme locuteur n'ecrit rien ;
  - une source inconnue ou un locuteur vide sont refuses ;
  - `main.py` branche bien la creation de la table au demarrage.

Usage : python test_voix/test_memoire_corrections.py
"""
import sqlite3
import sys
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

from modules import corrections  # noqa: E402

ECHECS = 0


def verifier(attendu, obtenu, quoi):
    global ECHECS
    if attendu == obtenu:
        print('  OK    %-46s %s' % (quoi, obtenu))
    else:
        print('  ECHEC %-46s attendu : %s   obtenu : %s'
              % (quoi, attendu, obtenu))
        ECHECS += 1


def _base_jetable(dossier):
    """Une base minimale : ces deux tables suffisent au geste de correction."""
    chemin = Path(dossier) / 'essai.db'
    conn = sqlite3.connect(str(chemin))
    conn.execute('CREATE TABLE speaker_attribution (book_id INTEGER NOT NULL, '
                 'chapter_index INTEGER NOT NULL, sentence_idx INTEGER NOT NULL, '
                 'speaker TEXT NOT NULL, '
                 'PRIMARY KEY (book_id, chapter_index, sentence_idx))')
    conn.execute('CREATE TABLE voices (book_id INTEGER NOT NULL, '
                 'character_name TEXT NOT NULL, line_count INTEGER DEFAULT 0, '
                 'PRIMARY KEY (book_id, character_name))')
    conn.execute("INSERT INTO voices VALUES (7, 'Oudarde', 0)")
    conn.execute("INSERT INTO voices VALUES (7, 'narration', 0)")
    conn.execute("INSERT INTO speaker_attribution VALUES (7, 3, 12, 'narration')")
    conn.execute("INSERT INTO speaker_attribution VALUES (7, 3, 13, 'Oudarde')")
    conn.commit()
    return conn


def main():
    print('LA MEMOIRE DES CORRECTIONS DE LOCUTEUR')
    print('')
    with tempfile.TemporaryDirectory() as dossier:
        conn = _base_jetable(dossier)

        print('LA TABLE')
        corrections.assurer_table(conn)
        corrections.assurer_table(conn)   # idempotence : ne doit rien casser
        tables = [r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'")]
        verifier(True, 'corrections_locuteur' in tables, 'la table existe')
        colonnes = [r[1] for r in conn.execute(
            'PRAGMA table_info(corrections_locuteur)')]
        verifier(True, 'texte' in colonnes, 'elle garde la PHRASE (texte)')
        verifier(True, 'avant' in colonnes and 'apres' in colonnes,
                 'elle garde AVANT et APRES')
        verifier(True, 'source' in colonnes and 'date' in colonnes,
                 'elle garde la SOURCE et la DATE')
        print('')

        print('REFUS (on n ecrit jamais n importe quoi)')
        try:
            corrections.enregistrer(conn, 7, 3, 12, '')
            verifier('refus', 'accepte', 'locuteur vide')
        except ValueError:
            verifier('refus', 'refus', 'locuteur vide')
        try:
            corrections.enregistrer(conn, 7, 3, 12, 'Oudarde', source='devinee')
            verifier('refus', 'accepte', 'source inconnue')
        except ValueError:
            verifier('refus', 'refus', 'source inconnue')
        print('')

        print('UNE CORRECTION (le geste complet)')
        identifiant = corrections.corriger_phrase(
            conn, 7, 3, 12, 'Oudarde', texte='\u2014 Ah bah !', source='humain',
            note='ecoute du soir')
        verifier(True, identifiant is not None, 'la correction est enregistree')
        verifier('Oudarde',
                 conn.execute('SELECT speaker FROM speaker_attribution WHERE '
                              'book_id = 7 AND chapter_index = 3 AND '
                              'sentence_idx = 12').fetchone()[0],
                 'la LECTURE suit (speaker_attribution)')
        verifier(2, conn.execute("SELECT line_count FROM voices WHERE "
                                 "character_name = 'Oudarde'").fetchone()[0],
                 'le nombre de repliques du personnage suit')
        ligne = conn.execute('SELECT avant, apres, texte, source, date FROM '
                             'corrections_locuteur ORDER BY id').fetchone()
        verifier(('narration', 'Oudarde', '\u2014 Ah bah !', 'humain'),
                 tuple(ligne[:4]), "l'AVANT est bien celui d'avant")
        verifier(True, bool(ligne[4]) and len(ligne[4]) >= 16,
                 'la date est notee')
        print('')

        print('DEUX CORRECTIONS DE LA MEME PHRASE (journal, pas etat)')
        corrections.corriger_phrase(conn, 7, 3, 12, 'narration',
                                    texte='\u2014 Ah bah !')
        verifier(2, corrections.compter(conn, 7), 'deux lignes au journal')
        verifier([('narration', 'Oudarde'), ('Oudarde', 'narration')],
                 [(r[0], r[1]) for r in conn.execute(
                     'SELECT avant, apres FROM corrections_locuteur '
                     'ORDER BY id')],
                 'la chaine des decisions est gardee')
        verifier(None, corrections.corriger_phrase(conn, 7, 3, 12, 'narration'),
                 'corriger vers le meme locuteur n ecrit rien')
        verifier(2, corrections.compter(conn, 7), 'aucune ligne en trop')
        print('')

        print('UNE PHRASE QUI N AVAIT AUCUN LOCUTEUR')
        corrections.corriger_phrase(conn, 7, 3, 99, 'Oudarde', texte='Test.')
        ligne = conn.execute('SELECT avant, apres FROM corrections_locuteur '
                             'ORDER BY id DESC LIMIT 1').fetchone()
        verifier((None, 'Oudarde'), (ligne[0], ligne[1]),
                 'la ligne est creee, avant est vide')
        print('')

        print('LIRE LE JOURNAL')
        dernieres = corrections.dernieres(conn, 7)
        verifier('narration', dernieres[(3, 12)]['apres'],
                 'dernieres() rend la DERNIERE decision')
        verifier(3, corrections.compter(conn, 7), 'compter() sur le livre')
        verifier(3, corrections.compter(conn), 'compter() sur tout')
        verifier(1, len(corrections.statistiques(conn)),
                 'statistiques() : un livre touche')
        verifier(3, len(corrections.lister(conn, 7)), 'lister() le livre')
        verifier(3, len(corrections.lister(conn)), 'lister() tout')
        verifier(0, corrections.compter(conn, 8), 'un autre livre : rien')
        conn.close()

    print('')
    print('LE BRANCHEMENT AU DEMARRAGE')
    source = (RACINE / 'main.py').read_text(encoding='utf-8')
    verifier(True, 'memoire_corrections.assurer_table(conn)' in source,
             'main.py cree la table au demarrage')
    outil = (RACINE / 'test_voix' / '_corriger_locuteur.py').read_text(
        encoding='utf-8')
    verifier(True, 'memoire_corrections.corriger_phrase' in outil,
             "l'outil de correction passe par le journal")
    print('')
    print('TOUT EST OK' if ECHECS == 0
          else '%d VERIFICATION(S) EN ECHEC' % ECHECS)
    return 0 if ECHECS == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
