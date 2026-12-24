# -*- coding: utf-8 -*-
"""Hand-picked Guns N' Roses top 25 for batch 26 (batch 25 was Linkin Park).

111 Guns N' Roses videos with a TAB flag were found in the corpus and the view
count was fetched for all of them (111/111).  The 25 songs below are the best
ones by views - one card per song, the most viewed video of a song wins.

The picks are given by video id, not by title: several channels uploaded the
same lesson twice under the same title, and the id keeps the choice exact.

Rules applied while picking:
  * one card per song - the most viewed video of a song wins;
  * the 2 songs that already have a card in songs.json are skipped
    (Don't Cry, Sweet Child O' Mine);
  * pure bass videos are skipped - this site publishes guitar lessons;
  * "Guitar Riffs", "Backing Track", "Chord Progression" and
    "Slow Tempo"/"(Melody)" re-uploads of the same song are not a new song;
  * a lesson of a different artist (Nazareth - Hair Of The Dog) is skipped.

    py -3.14 _b28_manifest.py
"""
import json
import os
import re

R = os.path.dirname(os.path.abspath(__file__))

# video id -> canonical song title
PICKS = [
    ('fRIQEDrzSHI', 'November Rain'),
    ('z_mC7TCJzbI', "Knockin' On Heaven's Door"),
    ('_8-VduMuFXw', 'Paradise City'),
    ('Q1LioCfSLQk', 'Welcome To The Jungle'),
    ('xUQV6x0Hm2o', 'Nightrain'),
    ('Z9ltIPJme4E', 'Estranged'),
    ('f3F16uD_0Ss', 'The Godfather'),
    ('2hWM-Kywuvw', 'Patience'),
    ('yRV9XmdRI-0', 'You Could Be Mine'),
    ('hhYUHaCxF-k', 'Civil War'),
    ('W0IzVPZ2dL4', 'Rocket Queen'),
    ('13EKv7tic54', 'Mr. Brownstone'),
    ('0ZaiApp4h-8', "It's So Easy"),
    ('YlhZW75Etno', "Double Talkin' Jive"),
    ('XE0QoQW0RGk', 'Hard Skool'),
    ('odLKbomK6zk', "Don't Damn Me"),
    ('7v9kXL1mX-0', 'Locomotive'),
    ('Tjm4nzsYxLY', 'Coma'),
    ('hdlpck7cqyI', 'Out Ta Get Me'),
    ('QeY32U_A12M', 'Appetite For Destruction'),
    ('LMFxcaGizyk', 'My Michelle'),
    ('SCv-tMDK7tM', 'Anything Goes'),
    ('PJKHLVa-EKM', 'Think About You'),
    ('54k9t69ZJv0', "You're Crazy"),
    ('2DzTOAy5AtI', "Since I Don't Have You"),
]


def main():
    cands = json.load(open(os.path.join(R, '_b28_gnr.json'), encoding='utf-8'))
    by_id = {c['id']: c for c in cands}

    out = []
    missing = []
    for vid, song in PICKS:
        c = by_id.get(vid)
        if not c:
            missing.append(vid)
            continue
        out.append({
            'song': song,
            'id': vid,
            'title': c['title'],
            'channel': c['channel'],
            'views': c.get('views', 0),
            'flags': c.get('flags', ''),
            'out': 'out_gz/Guns-N-Roses-%s.png'
                   % re.sub(r"[^A-Za-z0-9]+", '-', song).strip('-'),
        })

    print('picked %d / %d' % (len(out), len(PICKS)))
    if missing:
        print('MISSING ids: %s' % missing)
    seen = set()
    for r in out:
        assert r['song'] not in seen, 'dup song ' + r['song']
        seen.add(r['song'])
    out.sort(key=lambda r: -r['views'])
    print('\n%2s %-24s %9s  %-22s %s' % ('#', 'song', 'views', 'channel', 'id'))
    for i, r in enumerate(out, 1):
        print('%2d. %-24s %9d  %-22s %s' % (i, r['song'], r['views'],
                                           r['channel'][:22], r['id']))
    json.dump(out, open(os.path.join(R, '_b28_manifest.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\n-> _b28_manifest.json')


if __name__ == '__main__':
    main()
