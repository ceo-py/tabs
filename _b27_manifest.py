# -*- coding: utf-8 -*-
"""Hand-picked Linkin Park top 25 for batch 26 (batch 25 was Green Day).

188 Linkin Park videos with a TAB flag were found in the corpus and the view
count was fetched for all of them (188/188).  The 25 songs below are the best
ones by views - one card per song, the most viewed video of a song wins.

The picks are given by video id, not by title: several channels uploaded the
same lesson twice under the same title, and the id keeps the choice exact.

Rules applied while picking:
  * one card per song - the most viewed video of a song wins;
  * the 6 songs that already have a card in songs.json are skipped
    (Crawling, In The End, Numb, Shadow Of The Day, What I've Done);
  * pure bass videos are skipped - this site publishes guitar lessons;
  * "Top 10 ...", "10 Iconic Riffs", "20 Guitar Riffs" style videos are not a
    single song.

    py -3.14 _b27_manifest.py
"""
import json
import os
import re

R = os.path.dirname(os.path.abspath(__file__))

# video id -> canonical song title
PICKS = [
    ('tLwKSgq6b2I', 'Faint'),
    ('8UCQ_KnStPo', 'One Step Closer'),
    ('IYFoQFG_lwE', 'One More Light'),
    ('N5EsBoJPICw', 'Papercut'),
    ('S5sMw5cA6NY', 'A Place For My Head'),
    ('BtPULbwLvw4', 'New Divide'),
    ('7a8CDkHeBss', 'Somewhere I Belong'),
    ('QcaQO-BV_1s', 'Given Up'),
    ('h_OLsxqw-lA', 'Figure 09'),
    ('l1yjoQL9XVE', 'Lying From You'),
    ('CE6n0IUgKEo', 'From The Inside'),
    ('C7AZjqVR6IE', "Don't Stay"),
    ('wBtRnbsg7f8', 'No More Sorrow'),
    ('_mrxb0eYUgE', 'With You'),
    ('qqdCss5K96I', 'Points Of Authority'),
    ('qX-loEBDCCU', 'Bleed It Out'),
    ('HSK9hwkWE-8', 'Two Faced'),
    ('gEYzpSaefg4', 'Qwerty'),
    ('qqDG7DzJF6o', 'Breaking The Habit'),
    ('IxWZTIFX1kc', 'Heavy Is The Crown'),
    ('Dld3vjlYw7o', 'Runaway'),
    ('QmYWQVYwFWM', 'By Myself'),
    ('4C4SgJacZ-M', 'Pushing Me Away'),
    ('oOb9oqj2DmI', 'Hit The Floor'),
    ('k4YU9uPNI30', 'Forgotten'),
]


def main():
    cands = json.load(open(os.path.join(R, '_b27_linkin_park.json'), encoding='utf-8'))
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
            'out': 'out_gz/Linkin-Park-%s.png'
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
    print('\n%2s %-22s %9s  %-24s %s' % ('#', 'song', 'views', 'channel', 'id'))
    for i, r in enumerate(out, 1):
        print('%2d. %-22s %9d  %-24s %s' % (i, r['song'], r['views'],
                                           r['channel'][:24], r['id']))
    json.dump(out, open(os.path.join(R, '_b27_manifest.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\n-> _b27_manifest.json')


if __name__ == '__main__':
    main()
