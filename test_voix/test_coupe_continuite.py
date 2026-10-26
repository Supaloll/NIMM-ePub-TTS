# -*- coding: utf-8 -*-
"""La COUPE du banc de continuite : ne jamais manger de syllabe.

Le banc `_banc_qwen_continuite.py` coupe de l'audio a deux endroits :
  - variante E : l'audio d'un BLOC de phrases, pour retrouver les frontieres ;
  - variante F : l'audio « fin de la phrase precedente + phrase », pour ne
    garder que la phrase (le contexte glissant de Kyutai, en une requete).
Une coupe qui tombe mal mange un mot ou en laisse un : ce test verifie, sur un
signal FABRIQUE (aucun moteur, aucun modele, aucune voix), que la coupe tombe
toujours DANS un silence, et que les morceaux se recollent a l'identique.

Ce qu'il verifie :
  1. `_silences` : les deux pauses du signal sont trouvees, aux bonnes bornes ;
  2. `_coupes_pour` : chaque frontiere attendue tombe dans une pause (jamais
     dans un son), et deux frontieres ne prennent pas le meme silence ;
  3. `_decouper` : trois morceaux, et la duree totale est conservee ;
  4. `_contexte_de` : les 3 derniers mots (la regle du lecteur pour Kyutai) ;
  5. `_correlation` : 1,0 pour deux enveloppes identiques, et basse pour deux
     enveloppes sans rapport (c'est l'indice de « recopie du debut de A »).

Aucune base, aucun moteur, aucune facture. Il s'arrete en une seconde.
Usage : python test_voix/test_coupe_continuite.py
"""

import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(ICI.parent))
sys.stdout.reconfigure(encoding='utf-8')

import numpy as np                              # noqa: E402
import _banc_qwen_continuite as banc            # noqa: E402

ECHECS = 0


def verifier(nom, condition, detail=''):
    global ECHECS
    if condition:
        print('  OK    ' + nom)
    else:
        print('  ECHEC ' + nom + ('  -> ' + str(detail) if detail else ''))
        ECHECS += 1


def signal_de_trois_phrases():
    """Trois « phrases » (des sons) separees par deux pauses de 0,40 s."""
    taux = 24000
    bouffee = lambda duree: np.full(int(duree * taux), 0.30, dtype=np.float32)
    pause = np.zeros(int(0.40 * taux), dtype=np.float32)
    sons = np.concatenate([bouffee(1.00), pause, bouffee(1.50), pause,
                           bouffee(0.80)])
    return sons, taux


def main():
    print('')
    print('=' * 66)
    print(' LA COUPE DU BANC DE CONTINUITE (aucun moteur)')
    print('=' * 66)

    sons, taux = signal_de_trois_phrases()
    wav = banc._wav_depuis(sons, taux)
    textes = ['a' * 30, 'b' * 45, 'c' * 24]

    print('')
    print('1) les silences sont trouves, aux bonnes bornes')
    trous = banc._silences(sons, taux)
    verifier('deux silences', len(trous) == 2, trous)
    if len(trous) == 2:
        verifier('le premier commence a 1,00 s', abs(trous[0][0] - 1.0) < 0.05,
                 trous[0])
        verifier('le premier finit a 1,40 s', abs(trous[0][1] - 1.4) < 0.05,
                 trous[0])
        verifier('le second commence a 2,90 s', abs(trous[1][0] - 2.9) < 0.05,
                 trous[1])

    print('')
    print('2) la coupe tombe DANS la pause, jamais dans un son')
    coupes, details, _trous = banc._coupes_pour(wav, textes)
    verifier('deux frontieres', len(coupes) == 2, coupes)
    silences = [(1.0, 1.4), (2.9, 3.3)]
    for numero, (coupe, (debut, fin)) in enumerate(zip(coupes, silences), 1):
        verifier('frontiere %d : dans la pause (%.2f-%.2f)'
                 % (numero, debut, fin), debut <= coupe <= fin, coupe)
    if len(details) == 2:
        verifier('les deux frontieres ont pris deux silences DIFFERENTS',
                 details[0][2] != details[1][2], details)

    print('')
    print('3) le decoupage rend trois morceaux, sans perdre une seconde')
    morceaux = banc._decouper(wav, coupes)
    verifier('trois morceaux', len(morceaux) == 3, len(morceaux))
    total = sum(banc._duree(morceau) for morceau in morceaux)
    verifier("la duree totale est conservee (4,10 s)",
             abs(total - banc._duree(wav)) < 0.01, total)

    print('')
    print('4) le contexte : les 3 derniers mots (regle du lecteur)')
    verifier('trois mots demandes',
             banc._contexte_de('un deux trois quatre cinq') == 'trois quatre cinq',
             banc._contexte_de('un deux trois quatre cinq'))
    verifier('une phrase plus courte est prise entiere',
             banc._contexte_de('deux mots') == 'deux mots',
             banc._contexte_de('deux mots'))
    verifier('mots = 0 desactive le contexte', banc._contexte_de('a b c', 0) == '',
             banc._contexte_de('a b c', 0))

    print('')
    print("5) l'indice de recopie (correlation des enveloppes)")
    enveloppe = banc._enveloppe(sons, taux)
    verifier('deux enveloppes identiques : 1,0',
             abs(banc._correlation(enveloppe, enveloppe) - 1.0) < 0.01,
             banc._correlation(enveloppe, enveloppe))
    generateur = np.random.default_rng(7)
    autre = banc._enveloppe(
        (generateur.random(len(sons)).astype(np.float32) * 0.30), taux)
    verifier('deux enveloppes sans rapport : bien plus bas',
             banc._correlation(enveloppe, autre) < 0.6,
             banc._correlation(enveloppe, autre))

    print('')
    print('=' * 66)
    print('TOUT EST OK' if ECHECS == 0
          else '%d VERIFICATION(S) EN ECHEC' % ECHECS)
    print('=' * 66)
    return 0 if ECHECS == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
