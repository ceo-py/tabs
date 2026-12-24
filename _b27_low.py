# -*- coding: utf-8 -*-
"""List the low-view guitar candidates (below the 25th pick) so no song is
missed because of the view count alone.

    py -3.14 _b27_low.py [limit]
"""
import json
import os
import re
import sys

R = os.path.dirname(os.path.abspath(__file__))
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 157000


def main():
    cands = json.load(open(os.path.join(R, '_b27_linkin_park.json'), encoding='utf-8'))
    rows = sorted(cands, key=lambda c: -c.get('views', 0))
    low = [c for c in rows if c.get('views', 0) < LIMIT]
    print('under %d views: %d' % (LIMIT, len(low)))
    for c in low:
        t = c['title']
        if re.search(r'guitar', t, re.I) and not re.search(r'bass', t, re.I):
            print('%7d %-11s %-24s %s' % (c.get('views', 0), c['id'],
                                          c['channel'][:24], t))


if __name__ == '__main__':
    main()
