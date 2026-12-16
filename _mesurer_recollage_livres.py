# -*- coding: utf-8 -*-
"""MESURE (lecture seule) : ce que le RECOLLAGE des petits morceaux changerait.

Demande du 18/11/2026, apres le retour de Claude : le decoupage JETTE les
morceaux de 3 caracteres ou moins au lieu de les recoller (5 115 guillemets
fermants perdus sur quatre livres, plus des mots : « Il… », « Va. », « 1. »).
Le module essaye vit dans `_essais/recollage_20261118/decoupage.py` : il ajoute
deux regles (`REGLE_ACTUELLE_RECOLLE`, `REGLE_DIALOGUE_RECOLLE`) SANS toucher aux
deux anciennes, qui ont ete verifiees identiques au morceau pres.

Ce script ne modifie RIEN. Par livre il compte :
  - morceaux avant / apres, et guillemets fermants RECUPERES ;
  - ORPHELINS : nouveaux morceaux qui ne contiennent aucun ancien (donc sans
    voix enregistree) ;
  - INDEX DECALES : anciens morceaux dont le numero change (migration requise) ;
  - FUSIONS et chapitres REFUSES : doivent rester a zero (sinon on ne touche a rien).

Usage : python _mesurer_recollage_livres.py [book_id ...]
        (sans argument : tous les livres de la base)
"""
import importlib.util
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

from core import epub_parser

BASE = RACINE / 'data' / 'nimm_epub.db'
CHEMIN = RACINE / '_essais' / 'recollage_20261118' / 'decoupage.py'


def charger_essai():
    spec = importlib.util.spec_from_file_location('decoupage_essai', str(CHEMIN))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    if not CHEMIN.is_file():
        print('ARRET : module d essai introuvable : %s' % CHEMIN)
        return 2
    if not BASE.is_file():
        print('ARRET : base introuvable : %s' % BASE)
        return 2
    d = charger_essai()

    con = sqlite3.connect('file:' + str(BASE) + '?mode=ro', uri=True)
    livres = con.execute(
        'SELECT id, filename, title, COALESCE(decoupe_dialogue, 0) '
        'FROM books ORDER BY id').fetchall()
    con.close()
    demandes = [int(a) for a in sys.argv[1:] if a.strip().isdigit()]
    if demandes:
        livres = [l for l in livres if l[0] in demandes]

    print('=' * 78)
    print(' RECOLLER AU LIEU DE JETER : ce que cela changerait (lecture seule)')
    print('=' * 78)
    print(' %d livre(s). « decales » = anciens morceaux dont le NUMERO change.'
          % len(livres))
    print('')
    print(' %-4s %-34s %7s %7s %6s %7s %6s %5s'
          % ('id', 'livre', 'avant', 'apres', 'recup', 'orph.', 'decal', 'refus'))

    propres = []
    for book_id, fichier, titre, drapeau in livres:
        chemin = RACINE / 'data' / 'library' / fichier
        if not chemin.is_file():
            print(' %-4s %-34s   [fichier introuvable]' % (book_id, (titre or '')[:34]))
            continue
        try:
            chapitres = epub_parser.get_chapters(str(chemin))
        except Exception as erreur:
            print(' %-4s %-34s   [lecture impossible : %s]'
                  % (book_id, (titre or '')[:34], erreur))
            continue
        if drapeau:
            avant_regle, apres_regle = d.REGLE_DIALOGUE, d.REGLE_DIALOGUE_RECOLLE
        else:
            avant_regle, apres_regle = d.REGLE_ACTUELLE, d.REGLE_ACTUELLE_RECOLLE

        n_avant = n_apres = recuperes = orphelins = decales = refus = 0
        for chapitre in chapitres:
            texte = chapitre.get('text') or ''
            avant = d.phrases(texte, avant_regle)
            apres = d.phrases(texte, apres_regle)
            n_avant += len(avant)
            n_apres += len(apres)
            recuperes += (''.join(apres).count('\u00bb')
                          - ''.join(avant).count('\u00bb'))
            try:
                table = d.correspondance(texte, avant_regle, apres_regle)
            except ValueError:
                refus += 1
                continue
            orphelins += len(table['orphelins'])
            if table['fusions']:
                refus += 1
            decales += sum(1 for i, j in enumerate(table['table']) if i != j)

        print(' %-4s %-34s %7d %7d %6d %7d %6d %5d'
              % (book_id, (titre or '')[:34], n_avant, n_apres, recuperes,
                 orphelins, decales, refus))
        if decales == 0 and refus == 0:
            propres.append((book_id, titre))

    print('')
    print('-' * 78)
    if propres:
        print(' SANS MIGRATION (aucun index ne bouge) : %d livre(s)' % len(propres))
        for book_id, titre in propres:
            print('   livre %s : %s' % (book_id, titre))
        print(' Ce sont les livres ou le recollage peut s essayer a cout nul.')
    else:
        print(' Aucun livre sans decalage : la migration serait obligatoire partout.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
