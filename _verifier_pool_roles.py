# -*- coding: utf-8 -*-
"""Verification jetable : le pool met-il les voix a role reserve EN DERNIER ?

Lecture seule : importe le module (ce qui recalcule le pool, comme au demarrage)
et regarde l'ordre obtenu.
"""

import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

RACINE = Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE))

from modules import voice_casting as vc                    # noqa: E402
from modules.voice_casting import lire_annotations_voix    # noqa: E402


def role_de(ident):
    annotations = lire_annotations_voix()
    ann = annotations.get(ident) or annotations.get(vc._jumelle_neutts(ident)) or {}
    return (ann.get('role') or '').strip()


def main():
    for genre, pool in (('F', vc.DEDICATED_VOICES_F), ('M', vc.DEDICATED_VOICES_M)):
        reservees = [i for i in pool if vc._role_en_dernier(i)]
        premier_reserve = next((n for n, i in enumerate(pool)
                                if vc._role_en_dernier(i)), None)
        apres = pool[premier_reserve:] if premier_reserve is not None else []
        intrus = [i for i in apres if not vc._role_en_dernier(i)]
        print('%s : %d voix dont %d a role reserve' % (genre, len(pool), len(reservees)))
        print('   premiere voix a role reserve : indice %s (%s)'
              % (premier_reserve, pool[premier_reserve] if premier_reserve is not None else '-'))
        print('   roles en fin de pool : %s'
              % sorted({role_de(i) for i in reservees}))
        print('   voix NON reservees apres une reservee : %d %s'
              % (len(intrus), intrus[:4]))
        print('   tete de pool : %s' % ', '.join(pool[:5]))
        print('   fin de pool  : %s' % ', '.join(pool[-5:]))
        assert not intrus, 'ordre casse : %s' % intrus[:5]

    print('')
    print('roles representes dans les deux pools :')
    for genre, pool in (('F', vc.DEDICATED_VOICES_F), ('M', vc.DEDICATED_VOICES_M)):
        for role in sorted({role_de(i) for i in pool}):
            n = sum(1 for i in pool if role_de(i) == role)
            print('   %s role=%-12s %d' % (genre, role or '(vide)', n))
    print('')
    print('OK : toutes les voix a role reserve sont apres les autres')


if __name__ == '__main__':
    main()
