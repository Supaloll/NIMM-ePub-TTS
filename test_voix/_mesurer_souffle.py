# -*- coding: utf-8 -*-
"""MESURER LE SOUFFLE D'UN FICHIER DE VOIX. Lecture seule, aucun risque.

Un souffle ne s'entend pas de la meme facon selon l'endroit du spectre ou il
se cache. Cet outil donne trois chiffres, dans l'ordre d'utilite :

  1. MARGE voix/fond (en dB) : ecart entre le niveau de la PAROLE et le niveau
     du FOND dans les silences. C'est le chiffre qui compte : au-dessus de
     35 dB le fond est inaudible, sous 25 dB il s'entend. Un souffle vraiment
     important se voit la, avant toute oreille.
  2. AIGUS DU FOND (%) : part de l'energie du fond situee au-dessus de 5 kHz.
     Un souffle, c'est un fond fait d'aigus ; un ronflement, c'est un fond
     fait de graves (mesure aussi, colonne GRAVES).
  3. AIGUS DE LA VOIX (%) : la meme part, mais pendant la parole. Si elle est
     du meme ordre que celle du fond, la voix est elle-meme soufflante.

Les deux dernieres colonnes servent a choisir le remede : souffle = matage
des aigus apres debruitage ; ronflement = coupe-bas ; fond de parole = il faut
d'abord un debruitage (DeepFilterNet, atelier NIMM Voix).

Usage :
    python test_voix/_mesurer_souffle.py fichier1.wav fichier2.wav ...
"""
import math
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.stdout.reconfigure(encoding='utf-8')

FENETRE_S = 0.030
AIGUS_HZ = 5000.0
GRAVES_HZ = 80.0


def db(valeur):
    return 20.0 * math.log10(max(float(valeur), 1e-9))


def lire(chemin):
    """Retourne (signal mono float32, frequence)."""
    x, sr = sf.read(str(chemin), dtype='float32', always_2d=True)
    if x.shape[1] > 1:
        x = x.mean(axis=1)
    else:
        x = x[:, 0]
    return np.ascontiguousarray(x, dtype=np.float32), int(sr)


def analyser(chemin):
    x, sr = lire(chemin)
    taille = max(16, int(FENETRE_S * sr))
    saut = max(1, taille // 3)
    if len(x) < taille * 3:
        return None
    nb = 1 + (len(x) - taille) // saut
    indices = np.arange(taille)[None, :] + saut * np.arange(nb)[:, None]
    trames = x[indices] * np.hanning(taille).astype(np.float32)

    niveaux = np.array([db(np.sqrt(np.mean(t.astype(np.float64) ** 2)))
                        for t in trames])
    spectres = np.abs(np.fft.rfft(trames, axis=1)) ** 2
    frequences = np.fft.rfftfreq(taille, 1.0 / sr)

    ordre = np.argsort(niveaux)
    fond_idx = ordre[:max(1, int(0.20 * nb))]
    parole_idx = ordre[int(0.85 * nb):]

    def parts(idx):
        energie = spectres[idx].mean(axis=0)
        total = float(energie.sum()) or 1e-12
        aigus = float(energie[frequences >= AIGUS_HZ].sum())
        graves = float(energie[frequences < GRAVES_HZ].sum())
        return 100.0 * aigus / total, 100.0 * graves / total

    aigus_fond, graves_fond = parts(fond_idx)
    aigus_voix, graves_voix = parts(parole_idx)

    niveau_fond = float(np.percentile(niveaux, 10))
    niveau_parole = float(np.percentile(niveaux, 90))
    return {
        'freq': sr,
        'duree': len(x) / float(sr),
        'fond': niveau_fond,
        'parole': niveau_parole,
        'marge': niveau_parole - niveau_fond,
        'aigus_fond': aigus_fond,
        'aigus_voix': aigus_voix,
        'graves_fond': graves_fond,
        'graves_voix': graves_voix,
    }


def verdict(mesure):
    if mesure['marge'] < 25.0:
        return 'SOUFFLE AUDIBLE'
    if mesure['marge'] < 35.0:
        return 'fond present'
    return 'propre'


def main():
    if len(sys.argv) < 2:
        print('Usage : python test_voix/_mesurer_souffle.py fichier1.wav ...')
        return 1
    print('')
    print('MESURE DU SOUFFLE (lecture seule)')
    print('marge = niveau de la parole moins niveau du fond, dans les silences.')
    print('aigus = part de l energie au-dessus de 5 kHz ; graves = sous 80 Hz.')
    print('')
    print('%-34s %6s %5s %7s %7s %6s %7s %7s  %s'
          % ('fichier', 'duree', 'Hz', 'parole', 'fond', 'marge',
             'aigusF', 'aigusV', 'verdict'))
    for chemin in sys.argv[1:]:
        p = Path(chemin)
        if not p.is_file():
            print('%-34s  ABSENT' % p.name[:34])
            continue
        try:
            mesure = analyser(p)
        except Exception as erreur:  # noqa: BLE001 -- on veut le nom du probleme
            print('%-34s  ERREUR (%s)' % (p.name[:34], erreur))
            continue
        if mesure is None:
            print('%-34s  TROP COURT' % p.name[:34])
            continue
        print('%-34s %6.2f %5d %6.1f %7.1f %6.1f %7.1f %7.1f  %s'
              % (p.name[:34], mesure['duree'], mesure['freq'],
                 mesure['parole'], mesure['fond'], mesure['marge'],
                 mesure['aigus_fond'], mesure['aigus_voix'],
                 verdict(mesure)))
    print('')
    print('Lecture du tableau :')
    print('  marge >= 35 dB  : fond inaudible, la voix est propre.')
    print('  25 a 35 dB      : le fond s entend sur un casque, a surveiller.')
    print('  marge < 25 dB   : souffle audible, il faut debruiter la reference.')
    print('  aigusF eleve    : le fond est fait d aigus (souffle).')
    print('  gravesF eleve   : le fond est un ronflement (coupe-bas).')
    print('  marge > 60 dB   : le fond est du silence, la part d aigus ne')
    print('                    veut plus rien dire (24 % de presque rien).')
    print('')
    return 0


if __name__ == '__main__':
    sys.exit(main())
