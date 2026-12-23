# -*- coding: utf-8 -*-
"""Split the Nirvana top 25 into the four agent namespaces.

The split groups videos of the same source channel together, so an agent
measures one layout instead of many.

    py -3.14 _b25_split.py
"""
import json
import os

R = os.path.dirname(os.path.abspath(__file__))

ASSIGN = {
    'a': ['kdfQ6pUWjn4', 'S9v-1jFle1I', 'aSnqgew4Z2w',          # Mr. Tabs (real)
          'aX8P-KYAbuw', 'M8-iFUS_i3U', 'YjQd6dIMFuA',          # GuitarForce.Com
          'fVNt43sx33I'],                                     # Kevin Balke
    'b': ['9mNmVtwZtTM', 'bfYkN_lgCH8', '4MfV7YfFYA8', 'u-Xqb5LyAAY',   # Marc Sanz Guitar
          'cjqw1AhUHWs',                                     # Steven Perrone
          '5YhbFNv4hes'],                                    # guitar cover with tabs & chords
    'c': ['S4zCxNSoglU', 'MldgfuDwKVU', 'gHcjfTo4wB0', 'TAo5SsQUFJs',  # CWZ Guitar
          '-yOk8kKo2Yg', 'z9tMP0NOh2I'],                      # East Village Guitar Method
    'd': ['RZKd2vc5Wg0',                                     # christianvib
          'ojbOnznWljc',                                     # Nikola Gugoski
          '1YvujWJZh-0', 'VJtqYNZl9P0',                      # Dotti Brothers
          'mEzvB6Ss5tw', 'VZH4oap94O8'],                     # Jacopo Stella | Nirvana Legacy
}


def main():
    man = {m['id']: m for m in json.load(open(os.path.join(R, '_b25_manifest.json'),
                                             encoding='utf-8'))}
    for ns, ids in ASSIGN.items():
        rows = []
        for i in ids:
            m = dict(man[i])
            m['ns'] = ns
            m['spec'] = 'b25%s_spec/%s.json' % (ns, i)
            rows.append(m)
        p = os.path.join(R, '_b25%s.json' % ns)
        json.dump(rows, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('%s: %d songs -> %s' % (ns, len(rows), os.path.basename(p)))
        for r in rows:
            print('   %-22s %-28s %s' % (r['song'], r['channel'], r['id']))
    assert sorted(i for v in ASSIGN.values() for i in v) == sorted(man), 'assignment mismatch'
    print('\nall 25 assigned, every video in the manifest is used once')


if __name__ == '__main__':
    main()
