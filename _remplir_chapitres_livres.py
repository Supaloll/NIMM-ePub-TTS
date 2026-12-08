# -*- coding: utf-8 -*-
"""Remplit `books.chapter_words` pour les livres DEJA en base (08/12/2026).

La colonne est creee et remplie automatiquement a l'import d'un livre ; ce
script existe pour les livres importes AVANT, afin que leurs barres de
progression dans la bibliotheque ne retombent pas a zero.

Il n'ecrit QUE cette colonne (aucune progression, aucune voix, aucun casting).
A lancer une fois, puis il ne fait plus rien : les livres deja remplis sont
sautes (option --tout pour tout recalculer).
"""
import sys
import time
import sqlite3
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

RACINE = Path(r'g:\NIMM ePub')
sys.path.insert(0, str(RACINE))

import main  # noqa: E402  (init_db : la definition des colonnes vit la-bas)


def remplir(tout=False):
    main.init_db()                      # ajoute la colonne si elle manque
    conn = main.get_db()
    livres = conn.execute(
        "SELECT id, filename, title, chapter_words FROM books ORDER BY id"
    ).fetchall()

    remplis = 0
    for livre in livres:
        deja = livre["chapter_words"] or ""
        titre = (livre["title"] or livre["filename"])[:40]
        if deja and not tout:
            print('deja rempli : %s' % titre)
            continue
        chemin = main.LIBRARY_DIR / livre["filename"]
        if not chemin.exists():
            print('FICHIER ABSENT : %s -> %s' % (titre, chemin))
            continue
        debut = time.time()
        mots = main._liste_mots_des_chapitres(str(chemin))
        conn.execute("UPDATE books SET chapter_words = ? WHERE id = ?", (mots, livre["id"]))
        conn.commit()
        nb = len(mots.split(',')) if mots else 0
        print('%-40s %3d chapitres  %.1fs' % (titre, nb, time.time() - debut))
        remplis += 1

    conn.close()
    print()
    print('%d livre(s) rempli(s) sur %d.' % (remplis, len(livres)))
    return remplis


if __name__ == '__main__':
    remplir(tout='--tout' in sys.argv)
