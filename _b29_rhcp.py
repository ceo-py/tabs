# -*- coding: utf-8 -*-
"""Batch 27 = Red Hot Chili Peppers: the candidate videos of the merged group.

"RHCP" and "Red Hot Chili Peppers" are one band - the group is collected with
both spellings, the songs that already have a card are dropped and the rest
goes to the view-count step.

    py -3.14 _b29_rhcp.py
"""
import csv
import json
import os
import re
import sys

R = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, R)
import _b29_list as L

GROUP = 'red hot chili peppers'
ALIASES = {'rhcp', 'red hot chili peppers', 'red hot chili pepper'}


def main():
    rows = []
    with open(os.path.join(R, '_channels_all_videos.csv'), encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            if 'TAB' not in (r['flags'] or ''):
                continue
            if r['channel'] in L.SKIP_CHANNELS:
                continue
            if L.NOT_A_SONG.search(r['title']):
                continue
            parts = L.split_parts(r['title'])
            a = L.artist_of(r['channel'], r['title'], parts, set(), ALIASES)
            if L.norm(a) not in ALIASES:
                continue
            song = L.song_of(r['title'], a)
            if not song:
                continue
            rows.append({'artist': a, 'song': song, 'channel': r['channel'],
                         'title': r['title'], 'id': r['url'].rsplit('v=', 1)[-1],
                         'flags': r['flags']})

    # songs that already have a card
    songs = json.load(open(os.path.join(R, 'songs.json'), encoding='utf-8'))
    pub = {}
    for s in songs:
        if L.norm(s.get('artist', '')) in ALIASES or \
                L.norm(s.get('artist', '')).startswith('red hot chili'):
            pub[L.norm(s['title'])] = s['title']

    out = []
    for r in rows:
        k = L.norm(r['song'])
        r['published'] = pub.get(k, '')
        out.append(r)
    with open(os.path.join(R, '_b29_rhcp.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)

    print('видеа на групата: %d   вече публикувани песни: %d'
          % (len(out), len(pub)))
    for t in sorted(set(pub.values())):
        print('   публикувана: %s' % t)
    by = {}
    for r in out:
        by.setdefault(L.norm(r['song']), []).append(r)
    print('\nпесни: %d   без карта: %d'
          % (len(by), sum(1 for k, v in by.items() if not v[0]['published'])))


if __name__ == '__main__':
    main()
