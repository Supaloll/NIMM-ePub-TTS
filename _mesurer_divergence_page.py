# -*- coding: utf-8 -*-
"""MESURE (lecture seule) : la page et le serveur decoupent-ils pareil ?

POURQUOI (18/11/2026) : dans les deux implementations de la regle de decoupage
(`modules/decoupage.py` et `frontend/app.js`), la frontiere de mot (le `b`
antislash du motif) ne veut pas dire la meme chose. En Python elle est Unicode :
« e accent » est une lettre, donc « prédit » ne contient pas le mot « dit ». En
JavaScript elle est ASCII : « e accent » n'est pas un caractere de mot, donc la
page VOIT un verbe de parole dans « prédit », dans « dépensa » (radical
« pensa »), dans « détermina »... et elle coupe la ou le serveur ne coupe pas.

Consequence, dans un livre en mode dialogue : a partir de la premiere divergence,
tous les numeros de phrases GLISSENT d'un cran, et les voix enregistrees
(`speaker_attribution`) ne pointent plus sur la bonne phrase.

Ce script ne modifie RIEN : base ouverte sans droit d'ecriture, chapitres lus,
aucune ecriture. Il imite la page en relancant le MEME decoupage avec une
frontiere de mot ASCII (`re.ASCII`) et compte les divergences.

Usage : python _mesurer_divergence_page.py [book_id ...]
        (sans argument : tous les livres de la base)
"""
import re
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

from core import epub_parser
from modules import decoupage

BASE = RACINE / 'data' / 'nimm_epub.db'
MAX_EXEMPLES = 3

# La frontiere de mot de JavaScript est ASCII seule : on imite ce comportement.
MOTIF_PAGE = re.compile(r'\b(?:%s)' % '|'.join(decoupage.VERBES_DE_PAROLE),
                        re.IGNORECASE | re.ASCII)


def premiers_mots(texte, nombre=90):
    texte = ' '.join((texte or '').split())
    return texte if len(texte) <= nombre else texte[:nombre] + '...'


def main():
    if not BASE.is_file():
        print('ARRET : base introuvable : %s' % BASE)
        return 2

    con = sqlite3.connect('file:' + str(BASE) + '?mode=ro', uri=True)
    livres = con.execute(
        'SELECT id, filename, title, COALESCE(decoupe_dialogue, 0) '
        'FROM books ORDER BY id').fetchall()
    con.close()

    demandes = [int(a) for a in sys.argv[1:] if a.strip().isdigit()]
    if demandes:
        livres = [l for l in livres if l[0] in demandes]

    print('=' * 78)
    print(' LA PAGE ET LE SERVEUR DECOUPENT-ILS PAREIL ? (lecture seule)')
    print('=' * 78)
    print(' %d livre(s) examine(s).' % len(livres))
    print('')

    original = decoupage.MOTIF_VERBE_PAROLE
    livres_ko = 0
    chapitres_ko = 0
    avant_total = 0
    apres_total = 0

    for book_id, fichier, titre, drapeau in livres:
        chemin = RACINE / 'data' / 'library' / fichier
        if not chemin.is_file():
            print('-- livre %s : %s   [FICHIER INTROUVABLE, ignore]'
                  % (book_id, titre))
            continue
        try:
            chapitres = epub_parser.get_chapters(str(chemin))
        except Exception as erreur:
            print('-- livre %s : %s   [LECTURE IMPOSSIBLE : %s]'
                  % (book_id, titre, erreur))
            continue

        avant_livre = 0
        apres_livre = 0
        ko_livre = 0
        exemples = []
        for numero, chapitre in enumerate(chapitres):
            texte = chapitre.get('text') or ''
            decoupage.MOTIF_VERBE_PAROLE = original
            serveur = decoupage.phrases(texte, decoupage.REGLE_DIALOGUE)
            decoupage.MOTIF_VERBE_PAROLE = MOTIF_PAGE
            page = decoupage.phrases(texte, decoupage.REGLE_DIALOGUE)
            avant_livre += len(serveur)
            apres_livre += len(page)
            if len(serveur) == len(page):
                continue
            ko_livre += 1
            if len(exemples) < MAX_EXEMPLES:
                difference = min(len(serveur), len(page))
                for i in range(difference):
                    if serveur[i] != page[i]:
                        difference = i
                        break
                exemples.append((numero, difference,
                                 serveur[difference] if difference < len(serveur)
                                 else '(rien)',
                                 page[difference] if difference < len(page)
                                 else '(rien)'))
        decoupage.MOTIF_VERBE_PAROLE = original

        avant_total += avant_livre
        apres_total += apres_livre
        if ko_livre == 0:
            print('-- livre %s : %-40s %6d morceaux   identique'
                  % (book_id, (titre or '')[:40], avant_livre))
            continue

        livres_ko += 1
        chapitres_ko += ko_livre
        print('-- livre %s : %s%s'
              % (book_id, titre, '   [MODE DIALOGUE]' if drapeau else ''))
        print('   serveur %d morceaux, page %d morceaux, ecart %+d, %d chapitre(s) divergent(s)'
              % (avant_livre, apres_livre, apres_livre - avant_livre, ko_livre))
        for numero, rang, cote_serveur, cote_page in exemples:
            print('   ch.%d  morceau #%d' % (numero, rang))
            print('      serveur : |%s|' % premiers_mots(cote_serveur))
            print('      page    : |%s|' % premiers_mots(cote_page))

    print('')
    print('-' * 78)
    print(' BILAN : %d livre(s) divergent(s), %d chapitre(s) divergent(s)'
          % (livres_ko, chapitres_ko))
    print('         serveur %d morceaux / page %d morceaux (ecart %+d)'
          % (avant_total, apres_total, apres_total - avant_total))
    if livres_ko == 0:
        print(' VERDICT : page et serveur numerotent PAREIL sur ces livres.')
    else:
        print(' VERDICT : la page numerote AUTREMENT. Dans un livre en mode')
        print(' dialogue, les voix enregistrees glissent des le premier ecart.')
    return 0


if __name__ == '__main__':
    sys.exit(main())

