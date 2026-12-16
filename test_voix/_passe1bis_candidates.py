# -*- coding: utf-8 -*-
"""PASSE 1 BIS -- etape 1 : extraire les phrases a faire trancher (GRATUIT).

Le probleme (voir BACKLOG, 08/12/2026) : une phrase peut melanger deux voix, et
`modules/incises.py` ne sait pas trancher ce qui reste apres l'incise.

    « - Non, dit-il, pas ca. »                    -> « pas ca » est PRONONCE : juste
    « - Aa arhh..., fit Virgil, bouche ouverte. » -> « bouche ouverte » est du RECIT

Meme forme, sens oppose : aucune regle ne decide. Cette etape ne decide rien non
plus : elle EXTRAIT les phrases candidates d'un livre, avec leur contexte, dans
un fichier JSON que les deux moteurs (Gemini, puis un classifieur local)
rempliront chacun a leur tour -- pour qu'on compare sur EXACTEMENT les memes
phrases.

Filtre (mesure du 08/12, cf. `_diag_queues_incises.py`) : la queue ne contient
aucun guillemet, aucun marqueur de 1re/2e personne (le personnage ne parle plus)
et fait moins de 80 caracteres. Sur Terrienne : 34 phrases.

Sortie : `test_voix/passe1bis_<titre>_<date>.json` (ignore par Git : il contient
du texte du livre).

Usage :
    python test_voix/_passe1bis_candidates.py --livre 44
"""

import json
import re
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
sys.stdout.reconfigure(encoding='utf-8')

from core.epub_parser import get_chapters                       # noqa: E402
from modules import decoupage, incises                          # noqa: E402

BASE = RACINE / 'data' / 'nimm_epub.db'
BIBLIOTHEQUE = RACINE / 'data' / 'library'
DOSSIER = RACINE / 'test_voix'
LARGEUR = 78

# Les memes trois exclusions que `_diag_queues_incises.py`, et pour la meme
# raison : sans elles on enverrait au modele des suites de replique evidentes.
RE_PERSONNE = re.compile(
    r'\b(?:je|tu|vous|nous|me|moi|te|toi|mon|ma|mes|ton|ta|tes'
    r'|votre|vos|notre|nos|moi-meme|toi-meme)\b', re.IGNORECASE)
LONGUEUR_MAX = 80


def _arguments():
    options = {'livre': 44}
    for position, argument in enumerate(sys.argv):
        suivant = sys.argv[position + 1] if position + 1 < len(sys.argv) else ''
        if argument == '--livre':
            options['livre'] = int(suivant)
    return options


def _regle(dialogue, recolle):
    if recolle:
        return decoupage.REGLE_DIALOGUE_RECOLLE
    return decoupage.REGLE_DIALOGUE if dialogue else decoupage.REGLE_ACTUELLE


def _queue_apres_incise(phrase, spans):
    """(debut, fin) de ce qui reste apres la DERNIERE incise, ou None."""
    fin = max(f for _d, f in spans)
    debut = fin
    while debut < len(phrase) and phrase[debut] in ' ,;:\u00a0\t':
        debut += 1
    if debut >= len(phrase):
        return None
    return debut, len(phrase)


def _candidate(phrase, queue):
    texte = phrase[queue[0]:queue[1]].strip()
    if not texte or len(texte) > LONGUEUR_MAX:
        return False
    # Une queue qui n'est que ponctuation (« . », « … ») n'est pas une queue :
    # c'est la fin de la phrase. Meme garde-fou que `_diag_queues_incises.py`,
    # sans quoi on passe de 34 candidates a 146.
    if not re.search(r'[A-Za-z\u00c0-\u00ff]', texte):
        return False
    if re.search(r'[\u00ab\u00bb"]', texte):
        return False
    return not RE_PERSONNE.search(texte)


def main():
    options = _arguments()
    conn = sqlite3.connect('file:' + BASE.as_posix() + '?mode=ro', uri=True)
    livre = conn.execute(
        'SELECT title, filename, COALESCE(decoupe_dialogue, 0), '
        'COALESCE(decoupe_recolle, 0) FROM books WHERE id = ?',
        (options['livre'],)).fetchone()
    if livre is None:
        print('Livre %d inconnu.' % options['livre'])
        return 2
    titre, fichier, dialogue, recolle = livre
    chapitres = {r[0] for r in conn.execute(
        'SELECT DISTINCT chapter_index FROM speaker_attribution WHERE book_id = ?',
        (options['livre'],))}
    regle = _regle(dialogue, recolle)

    candidates = []
    for ch in get_chapters(str(BIBLIOTHEQUE / fichier)):
        if ch['index'] not in chapitres:
            continue
        phrases = decoupage.phrases(ch.get('text') or '', regle)
        locuteurs = {r[0]: r[1] for r in conn.execute(
            'SELECT sentence_idx, speaker FROM speaker_attribution '
            'WHERE book_id = ? AND chapter_index = ?',
            (options['livre'], ch['index']))}
        for index, phrase in enumerate(phrases):
            locuteur = locuteurs.get(index)
            if not locuteur or locuteur == 'narration':
                continue
            spans = incises.incises(phrase)
            if not spans:
                continue
            queue = _queue_apres_incise(phrase, spans)
            if queue is None or not _candidate(phrase, queue):
                continue
            candidates.append({
                'book_id': options['livre'],
                'chapter': ch['index'],
                'idx': index,
                'locuteur': locuteur,
                'phrase': phrase,
                'incises': [list(s) for s in spans],
                'incise': phrase[spans[-1][0]:spans[-1][1]],
                'queue_debut': queue[0],
                'queue_fin': queue[1],
                'queue': phrase[queue[0]:queue[1]].strip(),
                'avant': (phrases[index - 1] if index > 0 else '')[:300],
                'apres': (phrases[index + 1] if index + 1 < len(phrases)
                          else '')[:300],
                'gemini': None,
                'classifieur': None,
            })
    conn.close()

    sortie = DOSSIER / ('passe1bis_%s_%s.json'
                        % (re.sub(r'[^A-Za-z0-9]+', '_', titre)[:30],
                           datetime.now().strftime('%Y%m%d_%H%M')))
    sortie.write_text(json.dumps({'livre': options['livre'], 'titre': titre,
                                  'regle': regle,
                                  'date': datetime.now().isoformat(
                                      timespec='seconds'),
                                  'candidates': candidates},
                                 ensure_ascii=False, indent=1),
                      encoding='utf-8')

    print('=' * LARGEUR)
    print(' PASSE 1 BIS -- phrases candidates a faire trancher')
    print('=' * LARGEUR)
    print('  livre   : %s (id %d), regle %s' % (titre, options['livre'], regle))
    print('  phrases : %d' % len(candidates))
    print('  sortie  : %s' % sortie.relative_to(RACINE))
    print('')
    par_chapitre = {}
    for c in candidates:
        par_chapitre[c['chapter']] = par_chapitre.get(c['chapter'], 0) + 1
    print('  par chapitre : %s' % ', '.join(
        'ch.%d=%d' % (k, v) for k, v in sorted(par_chapitre.items())))
    print('')
    for c in candidates[:40]:
        print('  ch.%-3d #%-4d %-22s %s' % (c['chapter'], c['idx'],
                                            c['locuteur'][:22],
                                            c['phrase'][:70]))
        print('        incise : %-28s queue : %s'
              % (c['incise'][:28], c['queue'][:40]))
    print('')
    print('=' * LARGEUR)
    print(' ETAPE SUIVANTE : la reference Gemini')
    print('   python test_voix/_PAYANT_passe1bis_gemini.py --verifier')
    print('=' * LARGEUR)
    return 0


if __name__ == '__main__':
    sys.exit(main())
