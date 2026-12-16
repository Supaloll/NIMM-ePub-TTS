# -*- coding: utf-8 -*-
"""LE « LECTEUR UNIQUE » : la route du mode de lecture (16/12/2026).

Demande de Laurent : un livre DEJA CASTE doit pouvoir s'ecouter d'UNE SEULE VOIX
(« ca me permettra de tester les qualites des voix sur du long terme »). La page
suit le drapeau `books.multi_voice_enabled` ; ce test verrouille la ROUTE qui
l'ecrit (`PUT /api/books/{id}/multi_voice`), et surtout les deux promesses :

  1. **AUCUNE donnee du casting ne bouge** : ni `voices`, ni `speaker_attribution`,
     ni `cast_fiche`, ni `pov_narrateurs` -- donc rien a refaire ni a repayer ;
  2. **un livre NON caste ne peut pas passer en voix multiples** (la page grise
     deja ce cote : la route le refuse aussi).

Base JETABLE : un fichier temporaire. `main.DB_PATH` est detourne AVANT tout
appel -- la base du projet n'est JAMAIS touchee.

Usage : python test_voix/test_lecteur_unique.py
"""

import sys
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

from fastapi.testclient import TestClient                       # noqa: E402
import main                                                     # noqa: E402

ECHECS = 0


def verifier(nom, condition, detail=''):
    global ECHECS
    if condition:
        print('  OK    ' + nom)
    else:
        print('  ECHEC ' + nom + ('  -> ' + str(detail) if detail else ''))
        ECHECS += 1


TABLES_CASTING = ('voices', 'speaker_attribution', 'cast_fiche',
                  'pov_narrateurs', 'character_aliases')


def photo_du_casting():
    """Tout ce que le casting a ecrit pour le livre 1, table par table."""
    conn = main.get_db()
    photo = {}
    for table in TABLES_CASTING:
        lignes = conn.execute(
            'SELECT * FROM %s WHERE book_id = 1 ORDER BY 1, 2' % table
        ).fetchall()
        photo[table] = sorted(tuple(l) for l in lignes)
    conn.close()
    return photo


def etat_livre(identifiant):
    conn = main.get_db()
    ligne = conn.execute(
        'SELECT multi_voice_enabled, cast_status, narrateur_par_chapitre '
        'FROM books WHERE id = ?', (identifiant,)).fetchone()
    conn.close()
    return dict(ligne)


def main_test():
    with tempfile.TemporaryDirectory() as dossier:
        # LA BASE DE TRAVAIL : un fichier temporaire (voir l'entete).
        main.DB_PATH = Path(dossier) / 'essai.db'
        main.init_db()
        client = TestClient(main.app)

        conn = main.get_db()
        conn.execute(
            "INSERT INTO books (id, user_id, filename, title, cast_status,"
            " multi_voice_enabled, narrateur_par_chapitre)"
            " VALUES (1, 1, 'essai.epub', 'Essai', 'done', 1, 1)")
        conn.execute(
            "INSERT INTO books (id, user_id, filename, title, cast_status,"
            " multi_voice_enabled) VALUES (2, 1, 'vierge.epub', 'Vierge',"
            " 'none', 0)")
        conn.execute(
            "INSERT INTO voices (book_id, character_name, voice_id, pitch,"
            " genre, line_count) VALUES (1, 'Bran', 'qwen:BRAN', '+0Hz', 'H', 300)")
        conn.execute(
            "INSERT INTO speaker_attribution (book_id, chapter_index,"
            " sentence_idx, speaker) VALUES (1, 0, 0, 'Bran')")
        conn.execute(
            "INSERT INTO cast_fiche (book_id, character_name, genre, age)"
            " VALUES (1, 'Bran', 'H', 'adulte')")
        conn.commit()
        conn.close()

        avant = photo_du_casting()
        verifier('le decor est en place : un casting bien garni',
                 avant['voices'] and avant['speaker_attribution']
                 and avant['cast_fiche'], avant)

        print('')
        print('1) un livre caste passe en LECTEUR UNIQUE')
        res = client.put('/api/books/1/multi_voice?user_id=1',
                         json={'actif': False})
        verifier('la route repond 200', res.status_code == 200, res.status_code)
        verifier('elle confirme le mode', res.json().get('multi_voice_enabled')
                 is False, res.json())
        verifier('la base suit (drapeau a 0)',
                 etat_livre(1)['multi_voice_enabled'] == 0, etat_livre(1))
        verifier('le livre reste CASTE (cast_status inchange)',
                 etat_livre(1)['cast_status'] == 'done', etat_livre(1))
        verifier('le reglage « narrateur par chapitre » reste tel quel en base',
                 etat_livre(1)['narrateur_par_chapitre'] == 1, etat_livre(1))

        print('')
        print('2) aucune donnee du casting ne bouge')
        apres = photo_du_casting()
        verifier('voix, attributions, fiche du casting : IDENTIQUES',
                 apres == avant, apres)

        print('')
        print('3) et l on revient en VOIX MULTIPLES sans rien refaire')
        res = client.put('/api/books/1/multi_voice?user_id=1',
                         json={'actif': True})
        verifier('la route repond 200', res.status_code == 200, res.status_code)
        verifier('elle confirme le retour',
                 res.json().get('multi_voice_enabled') is True, res.json())
        verifier('la base suit (drapeau a 1)',
                 etat_livre(1)['multi_voice_enabled'] == 1, etat_livre(1))
        verifier('le casting est toujours la, a l identique',
                 photo_du_casting() == avant)

        print('')
        print('4) un livre NON CASTE ne peut pas passer en voix multiples')
        res = client.put('/api/books/2/multi_voice?user_id=1',
                         json={'actif': True})
        verifier('la route refuse (400)', res.status_code == 400, res.status_code)
        verifier('elle dit pourquoi',
                 'pas caste' in str(res.json().get('detail', '')).lower(),
                 res.json())
        verifier('le drapeau reste a 0',
                 etat_livre(2)['multi_voice_enabled'] == 0, etat_livre(2))
        res = client.put('/api/books/2/multi_voice?user_id=1',
                         json={'actif': False})
        verifier('... mais le lecteur unique est accepte (200)',
                 res.status_code == 200, res.status_code)

        print('')
        print('5) chaque profil reste chez lui')
        res = client.put('/api/books/1/multi_voice?user_id=2',
                         json={'actif': False})
        verifier('un autre profil : 404', res.status_code == 404,
                 res.status_code)
        verifier('le livre du profil 1 n a pas bouge',
                 etat_livre(1)['multi_voice_enabled'] == 1, etat_livre(1))

    return ECHECS


if __name__ == '__main__':
    echecs = main_test()
    print('')
    print('TOUT EST OK' if echecs == 0
          else '%d VERIFICATION(S) EN ECHEC' % echecs)
    sys.exit(0 if echecs == 0 else 1)
