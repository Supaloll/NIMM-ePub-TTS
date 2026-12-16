# -*- coding: utf-8 -*-
"""LE CACHE AUDIO CONTIENT-IL DES SILENCES ? (15/12/2026 — les phrases non lues)

Le defaut (constat de Laurent : « certaines phrases ne sont pas lues du tout ») :
Qwen rend PARFOIS une sortie vide. Le service relance 2 fois ; si les trois
essais sont vides, il renvoie quand meme un WAV **silencieux** en 200 OK. Le
lecteur le prend pour un audio valide et le MET EN CACHE -- et la phrase reste
muette POUR TOUJOURS, sans jamais redemander au moteur.

Mesure du 15/12/2026 sur *Terrienne* chapitre 2 : « – Non. » (phrase 262) avait
44 octets au cache (une en-tete WAV, zero echantillon) et « Je connais pas. »
un WAV de 0,16 s d'amplitude 11 sur 32767.

Cet outil parcourt `data/tts_cache` et signale les WAV dont le PIC est sous le
seuil du service (0,01 de la pleine echelle, soit 330 sur 32768).
SANS `--ecrire` : il ne supprime RIEN (lecture seule).
AVEC `--ecrire` : il supprime ces fichiers -- le cache est regenere a la
demande ; aucun texte, aucune base n'est touche.

Usage :
    python test_voix/_purger_cache_silencieux.py
    python test_voix/_purger_cache_silencieux.py --ecrire
"""

import sys
import wave
from array import array
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

CACHE = RACINE / 'data' / 'tts_cache'
# Meme seuil que le service Qwen (`SEUIL_SILENCE = 0.01` en amplitude flottante).
PIC_SILENCE = int(0.01 * 32768)
LARGEUR = 78


def pic_du_wav(chemin):
    """Pic d'amplitude d'un WAV (0 = vide ou illisible)."""
    try:
        with wave.open(str(chemin), 'rb') as w:
            if w.getsampwidth() != 2:
                return None
            donnees = w.readframes(w.getnframes())
    except Exception:
        return None
    if not donnees:
        return 0
    ech = array('h')
    ech.frombytes(donnees[:len(donnees) // 2 * 2])
    if not ech:
        return 0
    return max(max(ech), -min(ech))


def main():
    ecrire = '--ecrire' in sys.argv
    if not CACHE.exists():
        print('pas de cache : %s' % CACHE)
        return 0
    print('=' * LARGEUR)
    print(' CACHE AUDIO -- les silences (un audio vide ne doit pas rester en cache)')
    print('=' * LARGEUR)
    print('  dossier : %s' % CACHE)
    print('  seuil   : pic < %d (0,01 de la pleine echelle)' % PIC_SILENCE)
    print('')

    analyses = 0
    ignores = 0
    silencieux = []
    for chemin in sorted(CACHE.glob('*')):
        if not chemin.is_file():
            continue
        if chemin.suffix.lower() != '.wav':
            ignores += 1
            continue
        analyses += 1
        pic = pic_du_wav(chemin)
        if pic is None:
            ignores += 1
            continue
        if pic < PIC_SILENCE:
            silencieux.append((chemin, pic, chemin.stat().st_size))

    total = sum(taille for _c, _p, taille in silencieux)
    print('  WAV analyses : %d   (ignores : %d)' % (analyses, ignores))
    print('  SILENCIEUX   : %d  (%d octets, %.1f Mo)'
          % (len(silencieux), total, total / 1048576.0))
    print('')
    for chemin, pic, taille in silencieux[:20]:
        print('   pic %5d   %7d o   %s' % (pic, taille, chemin.name))
    if len(silencieux) > 20:
        print('   ... et %d autre(s)' % (len(silencieux) - 20))
    print('')
    if not silencieux:
        print('  RIEN A FAIRE.')
    elif not ecrire:
        print('  RIEN N A ETE SUPPRIME (lecture seule). Pour les retirer :')
        print('     python test_voix/_purger_cache_silencieux.py --ecrire')
    else:
        retires = 0
        for chemin, _pic, _taille in silencieux:
            try:
                chemin.unlink()
                retires += 1
            except OSError:
                pass
        print('  %d fichier(s) supprime(s) : ces phrases seront REDEMANDEES au'
              ' moteur a la prochaine lecture.' % retires)
    print('=' * LARGEUR)
    return 0


if __name__ == '__main__':
    main()
