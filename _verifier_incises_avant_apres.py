# -*- coding: utf-8 -*-
"""VERIFICATION JETABLE : le correctif des incises change-t-il le TEXTE PARLE ?

Compare, sur toutes les phrases des livres castes, l'ancien module (copie
`modules/incises.py.bak_avant_doublons_20261208`) et le nouveau.

Ce qui est attendu :
  - des phrases ou le nouveau resultat est PLUS LONG que l'ancien (du texte
    prononce etait detruit, il est restaure) ;
  - AUCUNE phrase videe ;
  - aucune phrase ou le nouveau resultat perd du texte sans raison.

Lecture seule, aucun appel payant. Sortie : `_verifier_incises_avant_apres.txt`.

Usage : python _verifier_incises_avant_apres.py
"""

import importlib.util
import sqlite3
import sys
from importlib.machinery import SourceFileLoader
from pathlib import Path

RACINE = Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

from core.epub_parser import get_chapters                       # noqa: E402
from modules import decoupage, incises as apres                 # noqa: E402

BASE = RACINE / 'data' / 'nimm_epub.db'
BIBLIOTHEQUE = RACINE / 'data' / 'library'
# La copie la PLUS RÉCENTE du module : chaque correctif d'`incises.py` laisse une
# copie datée, et c'est elle qui dit « comment c'était avant ».
COPIES = sorted((RACINE / 'modules').glob('incises.py.bak_avant_*'),
                key=lambda p: p.stat().st_mtime)
ANCIEN = COPIES[-1] if COPIES else None
LARGEUR = 78


def _charger_ancien():
    chargeur = SourceFileLoader('incises_avant', str(ANCIEN))
    spec = importlib.util.spec_from_loader('incises_avant', chargeur)
    module = importlib.util.module_from_spec(spec)
    chargeur.exec_module(module)
    return module


def _regle(dialogue, recolle):
    if recolle:
        return decoupage.REGLE_DIALOGUE_RECOLLE
    return decoupage.REGLE_DIALOGUE if dialogue else decoupage.REGLE_ACTUELLE


def main():
    if ANCIEN is None:
        print('Aucune copie datée de `incises.py` : il n y a rien à comparer.')
        return 2
    avant = _charger_ancien()
    conn = sqlite3.connect('file:' + BASE.as_posix() + '?mode=ro', uri=True)
    livres = conn.execute(
        'SELECT id, title, filename, COALESCE(decoupe_dialogue, 0), '
        'COALESCE(decoupe_recolle, 0) FROM books '
        'WHERE id IN (SELECT DISTINCT book_id FROM speaker_attribution) '
        'ORDER BY id').fetchall()

    total = changes = restaures = raccourcis = vides = 0
    exemples = []
    alertes = []

    for identifiant, titre, fichier, dialogue, recolle in livres:
        chemin = BIBLIOTHEQUE / fichier if fichier else None
        if not chemin or not chemin.exists():
            continue
        chapitres = {r[0] for r in conn.execute(
            'SELECT DISTINCT chapter_index FROM speaker_attribution '
            'WHERE book_id = ?', (identifiant,))}
        if not chapitres:
            continue
        regle = _regle(dialogue, recolle)
        for ch in get_chapters(str(chemin)):
            if ch['index'] not in chapitres:
                continue
            for index, phrase in enumerate(decoupage.phrases(
                    ch.get('text') or '', regle)):
                total += 1
                ancien = avant.retirer_incises(phrase)
                nouveau = apres.retirer_incises(phrase)
                if ancien == nouveau:
                    continue
                changes += 1
                if len(nouveau) > len(ancien):
                    restaures += 1
                elif len(nouveau) < len(ancien):
                    raccourcis += 1
                if not nouveau.strip() and phrase.strip():
                    vides += 1
                    alertes.append((identifiant, ch['index'], index, phrase,
                                    nouveau))
                if len(exemples) < 30:
                    exemples.append((identifiant, ch['index'], index, phrase,
                                     ancien, nouveau))

    print('=' * LARGEUR)
    print(' LE CORRECTIF DES INCISES CHANGE-T-IL LE TEXTE PARLE ?')
    print('  reference : %s' % ANCIEN.name)
    print('=' * LARGEUR)
    print('  phrases examinees            : %d' % total)
    print('  phrases dont la version parlee change : %d' % changes)
    print('     dont du texte est RESTAURE : %d' % restaures)
    print('     dont le texte raccourcit   : %d' % raccourcis)
    print('  phrases VIDES par le nouveau module   : %d' % vides)
    print('')
    print('--- les %d premiers changements' % len(exemples))
    for (identifiant, chapitre, index, phrase, ancien,
         nouveau) in exemples:
        print('')
        print('  livre %d ch.%d [%d]' % (identifiant, chapitre, index))
        print('      texte  : %s' % phrase[:105])
        print('      AVANT  : %s' % ancien[:105])
        print('      APRES  : %s' % nouveau[:105])
    if alertes:
        print('')
        print('--- ALERTES : phrases videes')
        for (identifiant, chapitre, index, phrase, nouveau) in alertes[:20]:
            print('  livre %d ch.%d [%d] %s' % (identifiant, chapitre, index,
                                                phrase[:90]))
    conn.close()
    print('')
    print('=' * LARGEUR)
    print(' A LIRE : les changements doivent RESTAURER du texte (AVANT coupe).')
    print('  Un raccourcissement est normal quand deux incises se recouvraient')
    print('  et que la seconde etait une FAUSSE incise (une question).')
    print('=' * LARGEUR)
    return 0


if __name__ == '__main__':
    sys.exit(main())
