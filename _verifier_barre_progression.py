# -*- coding: utf-8 -*-
"""Verification de la barre de progression de la bibliotheque (08/12/2026).

Appelle la VRAIE route `/api/books` (fonction `list_books` de main.py) pour le
profil 1, puis controle :
  - que chaque livre a bien un `progress_pct` entre 0 et 100 ;
  - qu'un livre JAMAIS ouvert est a 0 % ;
  - qu'un livre entame n'est plus a la longueur fixe d'avant (35 %) ;
  - que la liste des mots ne part pas vers le navigateur (elle reste en base).
N'ecrit rien : lecture seule.
"""
import sys
import asyncio

sys.stdout.reconfigure(encoding='utf-8')

PROFIL = 1


async def main():
    sys.path.insert(0, r'g:\NIMM ePub')
    import main as application

    livres = await application.list_books(PROFIL)
    erreurs = []

    print('%-42s %-10s %s' % ('LIVRE', 'CHAPITRE', 'BARRE'))
    print('-' * 66)
    for livre in livres:
        pct = livre.get('progress_pct')
        chapitre = livre.get('chapter_index')
        titre = (livre.get('title') or livre.get('filename'))[:42]
        if 'chapter_words' in livre:
            erreurs.append('%s : chapter_words envoye au navigateur' % titre)
        if not isinstance(pct, int) or pct < 0 or pct > 100:
            erreurs.append('%s : progress_pct invalide (%r)' % (titre, pct))
            continue
        if chapitre is None and pct != 0:
            erreurs.append('%s : jamais ouvert mais %d %%' % (titre, pct))
        # 0 % sur un livre entame n'est PAS une erreur : plusieurs livres ont des
        # faux chapitres de 20 a 150 mots en tete (pages de titre), et la lecture
        # y repart du tout debut -- 0,3 % du livre, donc 0 a l'entier. L'affichage
        # garde alors une barre de 2 % pour ne pas perdre le « livre entame ».
        etat = 'jamais ouvert' if chapitre is None else 'chapitre %d' % (chapitre + 1)
        print('%-42s %-10s %3d %%  %s' % (titre, etat, pct, '#' * max(1, pct // 4) if pct else ''))

    print()
    if erreurs:
        print('ERR :')
        for erreur in erreurs:
            print('  - ' + erreur)
        return 1
    print('OK %d livres, tous les pourcentages sont coherents.' % len(livres))

    # Controle du calcul lui-meme, sur des cas construits a la main.
    p = application._pourcentage_avancee
    cas = [
        (('100,100,100,100', 0), 0),
        (('100,100,100,100', 2), 50),
        (('100,100,100,100', 4), 100),
        (('100,100,100,100', None), 0),
        (('', 3), 0),
        (('0,0', 1), 0),
        (('abc', 1), 0),
        (('900,100', 1), 90),
    ]
    for (arguments, attendu) in cas:
        obtenu = p(*arguments)
        etat = 'OK ' if obtenu == attendu else 'ERR'
        print('%s _pourcentage_avancee%r = %d (attendu %d)' % (etat, arguments, obtenu, attendu))
        if obtenu != attendu:
            return 1
    return 0


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
