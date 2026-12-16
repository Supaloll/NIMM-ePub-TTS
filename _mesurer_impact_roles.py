# -*- coding: utf-8 -*-
"""Mesure jetable : effet de la regle « voix a role reserve en DERNIER » (21/11/2026).

On reconstitue l'ANCIEN pool (paliers d'etoiles, familles Qwen/Edge/Kokoro) par
un tri stable sur la cle d'origine, puis on compare les attributions du pool
ancien et du pool actuel sur les personnages REELS de livres deja castes.
Lecture seule.
"""

import sqlite3
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

RACINE = Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE))

from modules import voice_casting as vc                    # noqa: E402

BASE = str(RACINE / 'data' / 'nimm_epub.db')
LIVRES = [44, 28, 33, 34, 16]
RANG_FAMILLE = {'qwen': 0, 'edge': 1, 'kokoro': 2}


def famille(ident):
    return ident.split(':', 1)[0] if ':' in ident else 'edge'


def notes():
    table = {v['id']: int(v.get('stars', 0)) for v in vc.QWEN_VOICES}
    table.update({v['id']: int(v.get('stars', 0)) for v in vc.KOKORO_VOICES})
    table.update(dict(vc._EDGE_STARS))
    return table


def role_de(ident):
    annotations = vc.lire_annotations_voix()
    ann = annotations.get(ident) or annotations.get(vc._jumelle_neutts(ident)) or {}
    return (ann.get('role') or '').strip()


def main():
    note = notes()
    con = sqlite3.connect(BASE)
    for book_id in LIVRES:
        titre = con.execute('select title from books where id=?',
                            (book_id,)).fetchone()
        rows = list(con.execute(
            'select v.character_name, v.genre, v.voice_id, v.line_count, f.age '
            'from voices v left join cast_fiche f '
            '  on f.book_id = v.book_id and f.character_name = v.character_name '
            'where v.book_id = ? order by v.line_count desc', (book_id,)))
        if not rows:
            continue
        personnages = [{'nom': nom, 'genre': genre or 'H', 'age': age or 'adulte'}
                       for nom, genre, _v, _n, age in rows]
        compte = {nom: n for nom, _g, _v, n, _a in rows}

        pool_f = list(vc.DEDICATED_VOICES_F)
        pool_m = list(vc.DEDICATED_VOICES_M)
        ancien_f = sorted(pool_f, key=lambda i: (-note.get(i, 0),
                                                 RANG_FAMILLE.get(famille(i), 9)))
        ancien_m = sorted(pool_m, key=lambda i: (-note.get(i, 0),
                                                 RANG_FAMILLE.get(famille(i), 9)))

        vc.DEDICATED_VOICES_F, vc.DEDICATED_VOICES_M = ancien_f, ancien_m
        avant = vc.assign_voices(personnages, compte)
        vc.DEDICATED_VOICES_F, vc.DEDICATED_VOICES_M = pool_f, pool_m
        apres = vc.assign_voices(personnages, compte)

        changes = [n for n in avant if avant[n]['voice_id'] != apres[n]['voice_id']]
        reservees = [n for n in apres if role_de(apres[n]['voice_id'])
                     and apres[n]['line_count'] >= vc.MINOR_THRESHOLD]
        partages = len(apres) - len({v['voice_id'] for v in apres.values()})
        dedies = [n for n in apres if apres[n]['line_count'] >= vc.MINOR_THRESHOLD]

        def moyenne(table):
            valeurs = [note.get(table[n]['voice_id'], 0) for n in dedies]
            return (sum(valeurs) / float(len(valeurs))) if valeurs else 0.0

        print('')
        print('LIVRE %2d %-26s %3d roles dedies, %3d voix dediees'
              % (book_id, (titre[0] if titre else '?')[:26], len(dedies), len(apres)))
        print('   personnages qui changent de voix : %d' % len(changes))
        print('   roles dedies avec une voix a role reserve : %d' % len(reservees))
        print('   voix partagees (doublons) : %d' % partages)
        print('   etoiles moyennes : %.2f -> %.2f'
              % (moyenne(avant), moyenne(apres)))
        for nom in changes[:6]:
            print('      %-24s %-30s -> %-30s'
                  % (nom, avant[nom]['voice_id'], apres[nom]['voice_id']))
    con.close()


if __name__ == '__main__':
    main()
