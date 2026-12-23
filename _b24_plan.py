# -*- coding: utf-8 -*-
"""Show the next waves of lessons that are still to be built.

Reads REMAINING-LESSONS.md (214 rows left) and splits the next 25 into the
same four agent groups the last batch used (6/6/6/7).

    py -3.14 _b24_plan.py [wave_size]
"""
import json
import os
import re
from collections import Counter

R = os.path.dirname(os.path.abspath(__file__))


def rows():
    out = []
    for line in open(os.path.join(R, 'REMAINING-LESSONS.md'), encoding='utf-8'):
        if not line.startswith('| '):
            continue
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(c) >= 6 and c[0].isdigit():
            out.append({'n': int(c[0]), 'artist': c[1], 'song': c[2],
                        'tag': c[3], 'id': c[4].strip('`'), 'batch': c[5]})
    return out


def main():
    size = int(os.environ.get('WAVE', 25))
    data = rows()
    print('%d lessons left, %d artists\n' % (len(data), len({r['artist'] for r in data})))

    wave = 1
    i = 0
    while i < len(data):
        chunk = data[i:i + size]
        i += size
        print('=== wave %d  (%d lessons, rows %d-%d)'
              % (wave, len(chunk), chunk[0]['n'], chunk[-1]['n']))
        groups = {'a': [], 'b': [], 'c': [], 'd': []}
        keys = list(groups)
        for k, r in enumerate(chunk):
            groups[keys[k % 4]].append(r)
        for g, items in groups.items():
            print('   b24%s (%d)' % (g, len(items)))
            for r in items:
                print('      %-12s %-38s %-26s %s'
                      % (r['id'], r['artist'][:38], r['song'][:26], r['batch']))
        wave += 1
        if wave > 2:
            break

    print('\nremaining artists by lesson count:')
    for a, n in Counter(r['artist'] for r in data).most_common(15):
        print('   %-42s %d' % (a[:42], n))


if __name__ == '__main__':
    main()
