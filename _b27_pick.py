# -*- coding: utf-8 -*-
"""Rank the Linkin Park candidates for the hand-picked top 25.

Prints the candidates by views with a note for every reason a video is not
usable for a card: an already published song, a bass-only lesson, or a
video that is not a single song.

    py -3.14 _b27_pick.py [top]
"""
import json
import os
import re
import sys

R = os.path.dirname(os.path.abspath(__file__))

HAVE = {'Crawling', 'In The End', 'Numb', 'Shadow Of The Day',
        "What I've Done Acoustic", "What I've Done Electric"}

BASS = re.compile(r'\bbass\b', re.I)
GUITAR = re.compile(r'\bguitar\b', re.I)
MULTI = re.compile(r'\btop\s*\d|\b\d+\s*(?:iconic|songs|riffs|best)|'
                   r'\bmedley\b|\ball\s+songs\b|\bfull\s+album\b|\bcompilation\b',
                   re.I)


def main():
    top = int(sys.argv[1]) if len(sys.argv) > 1 else 70
    cands = json.load(open(os.path.join(R, '_b27_linkin_park.json'), encoding='utf-8'))
    rows = sorted(cands, key=lambda c: -c.get('views', 0))
    print('%-9s %-11s %-22s %s' % ('views', 'id', 'channel', 'title'))
    shown = 0
    for c in rows:
        t = c['title']
        tag = ''
        if BASS.search(t) and not GUITAR.search(t):
            tag = '  <-- BASS ONLY'
        elif MULTI.search(t):
            tag = '  <-- NOT ONE SONG'
        elif any(h.lower() in t.lower() for h in HAVE):
            tag = '  <-- ALREADY PUBLISHED'
        if shown < top or tag:
            print('%9d %-11s %-22s %s%s' % (c.get('views', 0), c['id'],
                                           c['channel'][:22], t, tag))
            shown += 1


if __name__ == '__main__':
    main()
