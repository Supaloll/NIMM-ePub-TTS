# -*- coding: utf-8 -*-
"""Copie de securite de la base avant d'ajouter la colonne `chapter_words`
(08/12/2026). On passe par l'API de sauvegarde de sqlite3 : la copie est
coherente meme si le serveur tourne encore et ecrit dans la base.
"""
import sys
import sqlite3
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

BASE = Path(r'g:\NIMM ePub\data\nimm_epub.db')
COPIE = Path(r'g:\NIMM ePub\data\nimm_epub.db.bak_avant_barre_progression_20261208')


def main():
    if COPIE.exists():
        print('ERR la copie existe deja : %s' % COPIE)
        return 1
    source = sqlite3.connect(str(BASE))
    cible = sqlite3.connect(str(COPIE))
    with cible:
        source.backup(cible)
    cible.close()
    source.close()
    print('OK copie : %s (%d octets)' % (COPIE.name, COPIE.stat().st_size))
    return 0


if __name__ == '__main__':
    sys.exit(main())
