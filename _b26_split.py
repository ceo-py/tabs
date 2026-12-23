# -*- coding: utf-8 -*-
"""Split the Green Day top 25 into the four agent namespaces.

The split groups videos of the same source channel together, so an agent
measures one layout instead of many.

    py -3.14 _b26_split.py
"""
import json
import os

R = os.path.dirname(os.path.abspath(__file__))

ASSIGN = {
    'a': ['NB7QGmuaf8s', 'MRjvLWPL9TE', 'wrhGKj2Gzf0', 'OUnDtlZ2IQQ',   # Dotti Brothers
          'poSLef1O4VI',                                            # Rock Factory
          'jBqMVslqNVE',                                            # GuitarZero2Hero
          'Y9j8Vm9VYz8'],                                           # Mike Atsushi
    'b': ['z22tDuAbAc0', 'JFPhk1xDn7o', 'i1rg72EAazc', 'jgifyoRYFzw',  # Steven Perrone
          'Mw_jXS2xXRQ', 'QNYTN49DaAk'],                            # Eu Toco Punk Assim
    'c': ['2DNZWDVCtCM', 'baGFeKn1T1k', 'F7I8l8VK8Ug', 'o_LT1xI28fg',  # DadRock TABS
          '-KZThAz9foY', 'nS6NK4HttIQ'],                            # Rockin Tabs
    'd': ['m6Nx9WWehmM',                                           # Eu Toco Punk Assim
          'oUB8mU1mw4Y', 'lgjDw8CTjTE',                            # Yuuki Tsujimura
          '1vCaTqZSvvk',                                            # CWZ Guitar
          'pm8Weo9qF1k',                                            # Rockin Tabs
          'GoaJD_Xyr1w'],                                           # Matt Ten
}


def main():
    man = {m['id']: m for m in json.load(open(os.path.join(R, '_b26_manifest.json'),
                                             encoding='utf-8'))}
    for ns, ids in ASSIGN.items():
        rows = []
        for i in ids:
            m = dict(man[i])
            m['ns'] = ns
            m['spec'] = 'b26%s_spec/%s.json' % (ns, i)
            rows.append(m)
        p = os.path.join(R, '_b26%s.json' % ns)
        json.dump(rows, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('%s: %d songs -> %s' % (ns, len(rows), os.path.basename(p)))
        for r in rows:
            print('   %-22s %-28s %s' % (r['song'], r['channel'], r['id']))
    assert sorted(i for v in ASSIGN.values() for i in v) == sorted(man), 'assignment mismatch'
    print('\nall 25 assigned, every video in the manifest is used once')


if __name__ == '__main__':
    main()
