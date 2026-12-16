# -*- coding: utf-8 -*-
"""LA CARTE DU CODE : elle ne doit pas se mettre a mentir (16/12/2026).

Pourquoi ce test. `CARTE_DU_CODE.md` est la page « je cherche quoi -> je regarde
ou » : le fichier et le NOM EXACT de la fonction, de la route, de la colonne ou
de l'element de page. Ce genre de page a un seul defaut possible, et il est
grave : **elle reste vraie jusqu'au jour ou le code est renomme**. Une carte
perimee coute plus cher qu'aucune carte, parce qu'on lui fait confiance.

Ce que ce test verifie, sans navigateur, sans moteur, sans toucher a rien :

  1. le document existe et porte ses huit sections ;
  2. chaque repere « `fichier` -> `nom` » designe un fichier qui EXISTE ;
  3. ce nom existe VRAIMENT dans ce fichier (une fonction, une route, une
     constante, un identifiant de la page ou une classe de style) ;
  4. chaque chemin de fichier cite entre accents graves existe aussi.

La regle d'ecriture de la carte est donc simple, et c'est ce test qui la tient :
un fichier -> ses noms, en les separant par des virgules ; pour passer a un
AUTRE fichier, on termine la liste par un point-virgule (la virgule ne sert
qu'a la suite des noms d'un meme fichier).

Usage : python test_voix/test_carte_du_code.py
"""

import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding='utf-8')

CARTE = RACINE / 'CARTE_DU_CODE.md'
ECHECS = 0


def verifier(nom, condition, detail=''):
    global ECHECS
    if condition:
        print('  OK    ' + nom)
    else:
        print('  ECHEC ' + nom + ('  -> ' + str(detail) if detail else ''))
        ECHECS += 1


# « `fichier.ext` -> `nom`, `nom2` » : le nom est en accents graves, juste apres
# la fleche ; la virgule ne prolonge QUE la liste d'un meme fichier.
MOTIF_REPERE = re.compile(
    r'`([A-Za-z0-9_./-]+\.(?:py|js|html|css))`\s*(?:\u2192|->)\s*'
    r'(`[^`]+`(?:\s*,\s*`[^`]+`)*)')
# Un chemin de fichier cite quelque part dans la carte (verification d'existence).
MOTIF_CHEMIN = re.compile(r'`([A-Za-z0-9_./-]+\.(?:py|js|html|css|md|bat|txt))`')
SECTIONS = ('## 1. ', '## 2. ', '## 3. ', '## 4. ',
            '## 5. ', '## 6. ', '## 7. ', '## 8. ')


def main():
    print('')
    print('1) la carte existe et elle a ses huit sections')
    if not CARTE.is_file():
        verifier('CARTE_DU_CODE.md existe', False, str(CARTE))
        return 1
    texte = CARTE.read_text(encoding='utf-8')
    verifier('CARTE_DU_CODE.md existe', True)
    for section in SECTIONS:
        verifier('section « %s »' % section.strip('# ').strip(), section in texte)

    print('')
    print('2) chaque repere designe un fichier qui existe')
    contenus = {}
    reperes = []
    for trouve in MOTIF_REPERE.finditer(texte):
        chemin = trouve.group(1)
        noms = re.findall(r'`([^`]+)`', trouve.group(2))
        for nom in noms:
            reperes.append((chemin, nom))
    fichiers = sorted({chemin for chemin, _ in reperes})
    print('   %d repere(s) sur %d fichier(s)' % (len(reperes), len(fichiers)))
    for chemin in fichiers:
        existe = (RACINE / chemin).is_file()
        verifier('le fichier cite %s existe' % chemin, existe)
        if existe:
            contenus[chemin] = (RACINE / chemin).read_text(encoding='utf-8')

    print('')
    print('3) chaque nom cite existe VRAIMENT dans son fichier')
    for chemin, nom in reperes:
        contenu = contenus.get(chemin)
        if contenu is None:
            continue                      # deja signale juste au-dessus
        verifier('%s -> %s' % (chemin, nom), nom in contenu)

    print('')
    print('4) les chemins cites en passant existent aussi')
    cites = sorted(set(MOTIF_CHEMIN.findall(texte)) - set(fichiers))
    for chemin in cites:
        verifier('le chemin %s existe' % chemin, (RACINE / chemin).is_file())

    return ECHECS


if __name__ == '__main__':
    echecs = main()
    print('')
    print('TOUT EST OK' if echecs == 0
          else '%d VERIFICATION(S) EN ECHEC' % echecs)
    sys.exit(0 if echecs == 0 else 1)
