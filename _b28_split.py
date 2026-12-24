# -*- coding: utf-8 -*-
"""Split the Guns N' Roses top 25 into the four agent namespaces.

24 of the 25 videos come from one channel (Mr. Tabs (real)) and one from Lex
Guitar Tabs, so the Mr. Tabs videos are spread over the three agents that get
a big batch and the Lex video goes to the fourth.  Every agent measures the
videos it owns on its own.

    py -3.14 _b28_split.py
"""
import json
import os

R = os.path.dirname(os.path.abspath(__file__))

ASSIGN = {
    'a': ['fRIQEDrzSHI', 'xUQV6x0Hm2o', 'yRV9XmdRI-0',           # Mr. Tabs (real)
          '0ZaiApp4h-8', '7v9kXL1mX-0', 'LMFxcaGizyk'],
    'b': ['z_mC7TCJzbI', 'Z9ltIPJme4E', 'hhYUHaCxF-k',           # Mr. Tabs (real)
          'YlhZW75Etno', 'Tjm4nzsYxLY', 'SCv-tMDK7tM'],
    'c': ['_8-VduMuFXw', 'f3F16uD_0Ss', 'W0IzVPZ2dL4',           # Mr. Tabs (real)
          'XE0QoQW0RGk', 'hdlpck7cqyI', 'PJKHLVa-EKM'],
    'd': ['Q1LioCfSLQk', '2hWM-Kywuvw', '13EKv7tic54',           # Mr. Tabs (real)
          'odLKbomK6zk', 'QeY32U_A12M', '54k9t69ZJv0',
          '2DzTOAy5AtI'],                                        # Lex Guitar Tabs
}


def main():
    man = {m['id']: m for m in json.load(open(os.path.join(R, '_b28_manifest.json'),
                                             encoding='utf-8'))}
    for ns, ids in ASSIGN.items():
        rows = []
        for i in ids:
            m = dict(man[i])
            m['ns'] = ns
            m['spec'] = 'b28%s_spec/%s.json' % (ns, i)
            rows.append(m)
        p = os.path.join(R, '_b28%s.json' % ns)
        json.dump(rows, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('%s: %d songs -> %s' % (ns, len(rows), os.path.basename(p)))
        for r in rows:
            print('   %-24s %-22s %s' % (r['song'], r['channel'], r['id']))
    assert sorted(i for v in ASSIGN.values() for i in v) == sorted(man), 'assignment mismatch'
    print('\nall 25 assigned, every video in the manifest is used once')


if __name__ == '__main__':
    main()
