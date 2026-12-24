# -*- coding: utf-8 -*-
"""Split the Linkin Park top 25 into the four agent namespaces.

The split groups videos of the same source channel together, so an agent
measures one layout instead of many.

    py -3.14 _b27_split.py
"""
import json
import os

R = os.path.dirname(os.path.abspath(__file__))

ASSIGN = {
    'a': ['tLwKSgq6b2I', 'S5sMw5cA6NY', 'BtPULbwLvw4', '7a8CDkHeBss',   # Dotti Brothers
          'QcaQO-BV_1s', 'h_OLsxqw-lA', 'CE6n0IUgKEo'],
    'b': ['C7AZjqVR6IE', 'wBtRnbsg7f8', '_mrxb0eYUgE',                 # Dotti Brothers
          'qqdCss5K96I', 'qX-loEBDCCU', 'gEYzpSaefg4',
          'IYFoQFG_lwE'],                                            # GuitarZero2Hero
    'c': ['qqDG7DzJF6o', 'Dld3vjlYw7o', 'QmYWQVYwFWM',                # Dotti Brothers
          '4C4SgJacZ-M', 'oOb9oqj2DmI', 'k4YU9uPNI30'],
    'd': ['8UCQ_KnStPo', 'N5EsBoJPICw', 'l1yjoQL9XVE',                # Nik Nocturnal
          'HSK9hwkWE-8', 'IxWZTIFX1kc'],                             # Marcus Andersen
}


def main():
    man = {m['id']: m for m in json.load(open(os.path.join(R, '_b27_manifest.json'),
                                             encoding='utf-8'))}
    for ns, ids in ASSIGN.items():
        rows = []
        for i in ids:
            m = dict(man[i])
            m['ns'] = ns
            m['spec'] = 'b27%s_spec/%s.json' % (ns, i)
            rows.append(m)
        p = os.path.join(R, '_b27%s.json' % ns)
        json.dump(rows, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('%s: %d songs -> %s' % (ns, len(rows), os.path.basename(p)))
        for r in rows:
            print('   %-22s %-24s %s' % (r['song'], r['channel'], r['id']))
    assert sorted(i for v in ASSIGN.values() for i in v) == sorted(man), 'assignment mismatch'
    print('\nall 25 assigned, every video in the manifest is used once')


if __name__ == '__main__':
    main()
