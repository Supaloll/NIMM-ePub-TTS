# -*- coding: utf-8 -*-
"""Verifie que la colonne `chapter_words` s'ajoute TOUTE SEULE sur une ancienne
base (08/12/2026).

On part de la copie de sauvegarde faite AVANT le changement (elle n'a donc pas
la colonne), on la copie dans un fichier jetable, on lance `init_db()` dessus, et
on controle : colonne presente, livres et progression intacts. Le fichier jetable
est supprime a la fin.
"""
import sys
import shutil
import sqlite3
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

RACINE = Path(r'g:\NIMM ePub')
ANCIENNE = RACINE / 'data' / 'nimm_epub.db.bak_avant_barre_progression_20261208'
JETABLE = RACINE / 'data' / '_test_migration_barre.db'


def colonnes(chemin, table):
    conn = sqlite3.connect(str(chemin))
    noms = [ligne[1] for ligne in conn.execute('PRAGMA table_info(%s)' % table)]
    conn.close()
    return noms


def compter(chemin, table):
    conn = sqlite3.connect(str(chemin))
    total = conn.execute('SELECT COUNT(*) FROM %s' % table).fetchone()[0]
    conn.close()
    return total


def main():
    if not ANCIENNE.exists():
        print('ERR sauvegarde absente : %s' % ANCIENNE)
        return 1
    if JETABLE.exists():
        JETABLE.unlink()
    shutil.copyfile(str(ANCIENNE), str(JETABLE))

    avant_colonnes = colonnes(JETABLE, 'books')
    avant_livres = compter(JETABLE, 'books')
    avant_progress = compter(JETABLE, 'progress')
    print('avant  : %d livres, %d progressions, chapter_words present : %s'
          % (avant_livres, avant_progress, 'chapter_words' in avant_colonnes))

    sys.path.insert(0, str(RACINE))
    import main
    main.DB_PATH = JETABLE
    main.init_db()

    apres_colonnes = colonnes(JETABLE, 'books')
    apres_livres = compter(JETABLE, 'books')
    apres_progress = compter(JETABLE, 'progress')
    print('apres  : %d livres, %d progressions, chapter_words present : %s'
          % (apres_livres, apres_progress, 'chapter_words' in apres_colonnes))

    erreurs = []
    if 'chapter_words' in avant_colonnes:
        erreurs.append('la sauvegarde avait deja la colonne : test sans interet')
    if 'chapter_words' not in apres_colonnes:
        erreurs.append('la colonne n a PAS ete ajoutee')
    if apres_livres != avant_livres:
        erreurs.append('livres modifies (%d -> %d)' % (avant_livres, apres_livres))
    if apres_progress != avant_progress:
        erreurs.append('progressions modifiees (%d -> %d)' % (avant_progress, apres_progress))

    conn = sqlite3.connect(str(JETABLE))
    vides = conn.execute(
        "SELECT COUNT(*) FROM books WHERE chapter_words IS NULL OR chapter_words = ''"
    ).fetchone()[0]
    conn.close()
    print('livres avec chapter_words vide sur la base migree : %d' % vides)

    JETABLE.unlink()
    print('fichier jetable supprime : %s' % JETABLE.name)

    if erreurs:
        print('ERR')
        for erreur in erreurs:
            print('  - ' + erreur)
        return 1
    print('OK la migration ajoute la colonne sans toucher aux donnees.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
