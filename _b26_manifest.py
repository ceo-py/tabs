# -*- coding: utf-8 -*-
"""Hand-picked Green Day top 25 for batch 25 (batch 24 was Nirvana).

216 Green Day videos with a TAB flag were found in the corpus (36 channels)
and the view count was fetched for all of them.  The 25 songs below are the
best ones by views - one card per song, the most viewed video of a song wins.

Rules applied while picking:
  * one card per song - the most viewed video of a song wins;
  * the 10 songs that already have a card in songs.json are skipped
    (21 Guns, American Idiot, Boulevard of Broken Dreams, Good Riddance,
     Holiday, Ordinary World, Still Breathing, Wake Me Up When September
     Ends, When I Come Around);
  * pure bass videos are skipped - this site publishes guitar lessons;
  * "Top 10 ...", "10 Iconic Riffs" style videos are not a single song.

    py -3.14 _b26_manifest.py
"""
import json
import os
import re

R = os.path.dirname(os.path.abspath(__file__))

# exact source video title -> canonical song title
PICKS = [
    ('GREEN DAY - Basket Case [GUITAR COVER + TAB]', 'Basket Case'),
    ('\u3010GREEN DAY\u3011[ Welcome To Paradise ] cover by Masuka | LESSON | GUITAR TAB',
     'Welcome To Paradise'),
    ('\u3010GREEN DAY\u3011[ She ] cover by Masuka | LESSON | GUITAR TAB', 'She'),
    ('Last Night on Earth |\u00a9Green Day |\u3010Guitar Cover\u3011with TABS',
     'Last Night on Earth'),
    ('Green Day - Letterbomb |Guitar Cover| |Tab|', 'Letterbomb'),
    ('Green Day - Waiting |Guitar Cover| |Tab|', 'Waiting'),
    ('BRAIN STEW Green Day GUITAR TAB & CHORDS | Easy ROCK GUITAR SONG Power Chords',
     'Brain Stew'),
    ('Bang Bang Guitar Tutorial Green Day Guitar Lesson |Greenday Tabs + Guitar Cover|',
     'Bang Bang'),
    ('Green Day - Nice Guys Finish Last |Guitar Cover| |Tab|', 'Nice Guys Finish Last'),
    ('\u3010GREEN DAY\u3011[ Fire, Ready, Aim ] cover by Masuka | LESSON | GUITAR TAB',
     'Fire, Ready, Aim'),
    ('\u3010GREEN DAY\u3011[ Father Of All ... ] cover by Masuka | LESSON | GUITAR TAB',
     'Father Of All'),
    ('Green Day - Burnout (Guitar Cover + TAB on Screen)', 'Burnout'),
    ('\u3010TAB\u3011Green Day - Hitchin\' A Ride [GUITAR COVER] [INSTRUMENTAL COVER] by Yuuki-T',
     "Hitchin' A Ride"),
    ('Green Day - 86 - Guitar Tab | Lesson | Cover | Tutorial', '86'),
    ('Learn Green Day\'s "Having a Blast" on Guitar! (Tab Included)', 'Having a Blast'),
    ('Green Day - Bobby Sox - Guitar Tab | Lesson | Cover | Tutorial', 'Bobby Sox'),
    ('Green Day - Longview (Guitar Cover + TAB on Screen)', 'Longview'),
    ('Green Day Jesus Of Suburbia Guitar Lesson / Guitar Tabs / Guitar Tutorial / Guitar Chords / Cover',
     'Jesus Of Suburbia'),
    ('\u3010TAB\u3011Green Day - Nuclear Family [GUITAR COVER] by Yuuki-T', 'Nuclear Family'),
    ('Paper Lanterns - Green Day - Guitar + Bass TABS Lesson', 'Paper Lanterns'),
    ('No One Knows - Green Day - Guitar + Bass TABS Lesson', 'No One Knows'),
    ('Green Day - Dilemma - Guitar Tab | Lesson | Cover | Tutorial', 'Dilemma'),
    ('2000 Light Years Away - Green Day - Guitar + Bass TABS Lesson',
     '2000 Light Years Away'),
    ('Going To Pasalacqua - Green Day - Guitar + Bass TABS Lesson', 'Going To Pasalacqua'),
    ('Green Day - Pulling Teeth (Guitar Cover + TAB on Screen)', 'Pulling Teeth'),
]


def norm(s):
    s = re.sub(r'[\u2018\u2019\u201c\u201d]', "'", s)
    return re.sub(r'\s+', ' ', s).strip().lower()


def main():
    cands = json.load(open(os.path.join(R, '_b26_green_day.json'), encoding='utf-8'))
    by_title = {}
    for c in cands:
        by_title.setdefault(norm(c['title']), []).append(c)

    out = []
    missing = []
    for raw, song in PICKS:
        hit = by_title.get(norm(raw))
        if not hit:
            missing.append(raw)
            continue
        c = hit[0]
        out.append({
            'song': song,
            'id': c['id'],
            'title': c['title'],
            'channel': c['channel'],
            'views': c.get('views', 0),
            'flags': c.get('flags', ''),
            'out': 'out_gz/Green-Day-%s.png' % re.sub(r"[^A-Za-z0-9]+", '-', song).strip('-'),
        })

    print('picked %d / %d' % (len(out), len(PICKS)))
    if missing:
        print('MISSING:')
        for m in missing:
            print('  ' + m)
    seen = set()
    for r in out:
        assert r['song'] not in seen, 'dup song ' + r['song']
        seen.add(r['song'])
    out.sort(key=lambda r: -r['views'])
    print('\n%2s %-22s %9s  %-24s %s' % ('#', 'song', 'views', 'channel', 'id'))
    for i, r in enumerate(out, 1):
        print('%2d. %-22s %9d  %-24s %s' % (i, r['song'], r['views'],
                                           r['channel'][:24], r['id']))
    json.dump(out, open(os.path.join(R, '_b26_manifest.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\n-> _b26_manifest.json')


if __name__ == '__main__':
    main()
