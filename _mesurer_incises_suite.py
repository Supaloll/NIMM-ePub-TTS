# -*- coding: utf-8 -*-
"""Mesure jetable : apres une incise FERMEE, quelle suite de texte trouve-t-on ?

Sert au chantier « incise en deux parties » (Terrienne, ch. 2) : on veut savoir
combien de phrases, dans de vrais livres, portent du texte APRES l'incise, et a
quoi ce texte ressemble (apposition narrative ? reprise de replique ?).

Lecture seule. Usage : python _mesurer_incises_suite.py [livre ...]
"""

import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

RACINE = Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE))

from core.epub_parser import get_chapters              # noqa: E402
from modules import decoupage                          # noqa: E402
from modules.incises import incises, _ferme_ou_terminal  # noqa: E402

LIVRES = {
    44: 'Terrienne - Mourlevat, Jean-Claude.epub',
    16: 'Le comte de Monte-Cristo - Tome 5 - Alexandre Dumas.epub',
    28: 'Stephen King - 22-11-63.epub',
}
ECHANTILLON = 40


def a_des_lettres(t):
    return any(c.isalpha() for c in t)


def main():
    choisis = [int(a) for a in sys.argv[1:]] or [44, 16, 28]
    for bid in choisis:
        chemin = RACINE / 'data' / 'library' / LIVRES[bid]
        chapitres = get_chapters(str(chemin))
        phrases = 0
        avec_incise = 0
        avec_suite = 0
        suites_lettres = 0
        exemples = []
        for chap in chapitres:
            for p in decoupage.phrases(chap.get('text') or '',
                                       decoupage.REGLE_DIALOGUE_RECOLLE):
                phrases += 1
                spans = incises(p)
                if not spans:
                    continue
                avec_incise += 1
                debut, fin = spans[0]
                suite = p[fin:].strip(' \u00a0')
                if not suite:
                    continue
                avec_suite += 1
                if a_des_lettres(suite):
                    suites_lettres += 1
                if len(exemples) < ECHANTILLON and a_des_lettres(suite):
                    exemples.append((p[:debut], p[debut:fin], suite))
        print('')
        print('=' * 78)
        print('LIVRE %d : %d phrases, %d avec incise, %d avec du texte APRES, '
              'dont %d avec de vraies lettres'
              % (bid, phrases, avec_incise, avec_suite, suites_lettres))
        print('=' * 78)
        for avant, incise, suite in exemples:
            print('  AVANT  : %r' % avant)
            print('  INCISE : %r' % incise)
            print('  SUITE  : %r' % suite)
            print('')


if __name__ == '__main__':
    main()
