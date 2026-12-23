# -*- coding: utf-8 -*-
"""Check which channels the metadata dumps cover and how many records they hold.

    py -3.14 _b25_metacheck.py
"""
import json
import os
from collections import Counter

R = os.path.dirname(os.path.abspath(__file__))
FILES = ['gz_meta.json'] + ['gz_meta_part_%d.jsonl' % i for i in range(6)]


def main():
    for f in FILES:
        p = os.path.join(R, f)
        if not os.path.exists(p):
            print('%-24s missing' % f)
            continue
        chans = Counter()
        n = 0
        views = 0
        with open(p, encoding='utf-8') as fh:
            for line in fh:
                line = line.strip()
                if not line or line[0] != '{':
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                n += 1
                chans[d.get('channel', '?')] += 1
                if d.get('view_count'):
                    views += 1
        print('%-24s %8d records, %7d with views, %d channels'
              % (f, n, views, len(chans)))
        if len(chans) <= 12:
            print('    ', dict(chans))


if __name__ == '__main__':
    main()
