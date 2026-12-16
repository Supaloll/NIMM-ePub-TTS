# -*- coding: utf-8 -*-
"""PASSE ECHANGES -- etape 1 : decouper un chapitre en CONVERSATIONS (GRATUIT).

Demande de Laurent, 15/12/2026 : « un LLM n'est pas au niveau d'un enfant de
12 ans pour comprendre qui parle dans un texte ». Le constat venait de
*Terrienne* (livre 44), phrases 308 a 317 du chapitre 2 : le modele s'etait
decale d'un tour, puis avait continue a alterner a partir du mauvais pied.

Pourquoi cette passe. La Passe 1 envoie au modele des LOTS de 150 phrases
numerotees et lui demande un locuteur par phrase, comme un formulaire. Rien
dans le prompt ne dit que les repliques en tiret ALTERNE, et le format de
reponse ne demande jamais de reconstituer l'echange. Un lecteur humain, lui,
lit une CONVERSATION.

Cette etape ne coute rien : elle decoupe le chapitre en ECHANGES (suites de
repliques separees par de la narration courte), et montre ce que le modele
recevrait pour chacun. L'appel a l'IA viendra dans un second outil (PAYANT).

Usage :
    python test_voix/_passe_echanges_decouper.py --livre 44
    python test_voix/_passe_echanges_decouper.py --livre 44 --apercu 308
"""

import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

from core.epub_parser import get_chapters                       # noqa: E402
from modules.decoupage import (REGLE_ACTUELLE, REGLE_DIALOGUE,  # noqa: E402
                               REGLE_ACTUELLE_RECOLLE,
                               REGLE_DIALOGUE_RECOLLE, phrases)
# LA REGLE VIT DANS `modules/echanges.py` (15/12/2026) : le casting l'appelle
# aussi. Cet outil d'atelier ne fait plus que l'afficher.
from modules import echanges as _echanges                        # noqa: E402

BASE = RACINE / 'data' / 'nimm_epub.db'
BIBLIOTHEQUE = RACINE / 'data' / 'library'

# Trous de narration toleres AU MILIEU d'un echange, en PHRASES (mesure du
# 15/12/2026 : comptes en PARAGRAPHES, un seul paragraphe de 7 phrases se
# lisait comme un trou de 1 -- et l'echange avalait alors deux scenes
# differentes, le ferrailleur et Anne Collodi, que le modele a confondues).
MAX_NARRATION = 3
# Taille maximale d'un echange envoye au modele, en phrases. Au-dela on coupe
# a la PLUS LONGUE pause de narration (jamais au milieu d'une replique, et
# jamais entre deux phrases sans pause : le 15/12/2026 la coupure au milieu a
# separe en deux l'echange de Laurent, phrases 273-321).
MAX_PHRASES = 60


def _arguments():
    options = {'livre': 44, 'apercu': None, 'chapitre': None}
    for position, argument in enumerate(sys.argv):
        suivant = sys.argv[position + 1] if position + 1 < len(sys.argv) else ''
        if argument == '--livre':
            options['livre'] = int(suivant)
        elif argument == '--apercu':
            options['apercu'] = int(suivant)
        elif argument == '--chapitre':
            options['chapitre'] = int(suivant)
    return options


def regle_du_livre(con, book_id):
    """La MEME regle que le casting (`_regle_du_livre`, main.py)."""
    row = con.execute("select filename, decoupe_dialogue, decoupe_recolle "
                      "from books where id=?", (book_id,)).fetchone()
    if row[1]:
        regle = REGLE_DIALOGUE_RECOLLE if row[2] else REGLE_DIALOGUE
    else:
        regle = REGLE_ACTUELLE_RECOLLE if row[2] else REGLE_ACTUELLE
    return row[0], regle


def est_replique(texte):
    return _echanges.est_replique(texte)


def paragraphs(texte, regle):
    return _echanges.paragraphs(texte, regle)


def echanges_du_chapitre(texte, regle, groupes=None):
    return _echanges.echanges_du_chapitre(texte, regle, groupes)


def _couper_long(texte, regle, d, f, groupes=None):
    return _echanges._couper_long(texte, regle, d, f, groupes)


def paragraphes_repliques(texte, regle, d, f, groupes=None):
    return _echanges.paragraphes_repliques(texte, regle, d, f, groupes)


def alternance_rompue(texte, regle, locuteurs, d, f, groupes=None):
    return _echanges.alternance_rompue(texte, regle, locuteurs, d, f, groupes)


def apercu_chapitre(ch, liste, locuteurs, cible, regle):
    groupes = paragraphs(ch['text'], regle)
    echanges = echanges_du_chapitre(ch['text'], regle, groupes)
    for d, f in echanges:
        if not d <= cible <= f:
            continue
        n_repliques, ruptures, incoherences = alternance_rompue(
            ch['text'], regle, locuteurs, d, f, groupes)
        print('\nECHANGE du chapitre %d : phrases %d a %d (%d phrases, '
              '%d repliques, %d ruptures %s, %d incoherences %s)'
              % (ch['index'], d, f, f - d + 1, n_repliques, len(ruptures),
                 ruptures if ruptures else '',
                 len(incoherences), incoherences if incoherences else ''))
        for i in range(max(0, d - 2), min(len(liste), f + 3)):
            marque = '   <<<' if i == cible else ''
            print('  %4d [%s] %s%s' % (i, locuteurs.get(i, '??'), liste[i],
                                       marque))

def main():
    options = _arguments()
    con = sqlite3.connect(str(BASE))
    fichier, regle = regle_du_livre(con, options['livre'])
    chemin = str(BIBLIOTHEQUE / fichier)
    print('LIVRE %d : %s  (regle %s)' % (options['livre'], fichier, regle))

    total_echanges = 0
    total_phrases = 0
    total_repliques = 0
    total_rompues = 0
    total_incoherences = 0
    for ch in get_chapters(chemin):
        if options['chapitre'] is not None and ch['index'] != options['chapitre']:
            continue
        liste = phrases(ch['text'], regle)
        locuteurs = dict(con.execute(
            "select sentence_idx, speaker from speaker_attribution "
            "where book_id=? and chapter_index=?",
            (options['livre'], ch['index'])).fetchall())
        if options['apercu'] is not None:
            apercu_chapitre(ch, liste, locuteurs, options['apercu'], regle)
            continue
        groupes = paragraphs(ch['text'], regle)
        echanges = echanges_du_chapitre(ch['text'], regle, groupes)
        total_echanges += len(echanges)
        for d, f in echanges:
            total_phrases += f - d + 1
            n_repliques, ruptures, incoherences = alternance_rompue(
                ch['text'], regle, locuteurs, d, f, groupes)
            total_repliques += n_repliques
            total_rompues += len(ruptures)
            total_incoherences += len(incoherences)
            if ruptures or incoherences:
                print('   ch%-3d %4d-%4d  %2d repliques  ruptures %s  '
                      'incoherences %s'
                      % (ch['index'], d, f, n_repliques,
                         ruptures or '-', incoherences or '-'))
    if options['apercu'] is None:
        print('\n%d echanges, %d phrases envoyees si on les relit tous, '
              '%d repliques, %d ruptures d alternance, %d incoherences'
              % (total_echanges, total_phrases, total_repliques,
                 total_rompues, total_incoherences))
    con.close()


if __name__ == '__main__':
    main()
