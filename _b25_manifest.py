# -*- coding: utf-8 -*-
"""Hand-picked Nirvana top 25 for batch 24 (Nirvana batch).

The channel titles are far too inconsistent for a pure regex harvest
("Nirvana - Breed - Guitar Tab | Lesson | Cover | Tutorial",
"\u3010NIRVANA\u3011[ Rape Me ] cover by Masuka | LESSON | GUITAR TAB",
"Top 10 Nirvana Songs for Acoustic Guitar ..."), so the 25 songs are picked by
hand out of the 272 TAB-flagged Nirvana videos and the best video per song
(the one with the most views) is the source.

Rules applied while picking:
  * one card per song - the most viewed video of a song wins;
  * songs that already have a card in songs.json are skipped
    (About A Girl, Come As You Are, Heart Shaped Box, Lithium, Polly,
     Smells Like Teen Spirit, The Man Who Sold The World MTV Unplugged);
  * "Top 10 ...", "10 Easy Riffs", "Evolution of Nirvana" style videos are
    not a single song and are skipped;
  * bass tab videos are skipped - this site publishes guitar lessons.

    py -3.14 _b25_manifest.py
"""
import json
import os
import re

R = os.path.dirname(os.path.abspath(__file__))

# song -> (exact title of the source video, canonical song title)
PICKS = [
    ('Nirvana - In Bloom - Guitar Tab | Lesson | Cover | Tutorial',
     'In Bloom'),
    ('Something In The Way - Nirvana THE BATMAN SONG | Guitar TAB Tutorial Cover Chirstianvib',
     'Something In The Way'),
    ('Nirvana - You Know You\'re Right - Guitar Tab | Lesson | Cover | Tutorial',
     'You Know You\'re Right'),
    ('Nirvana - Breed - Guitar Tab | Lesson | Cover | Tutorial',
     'Breed'),
    ('Nirvana - All Apologies (Guitar lesson with TAB)',
     'All Apologies'),
    ('\u3010NIRVANA\u3011[ Rape Me ] cover by Masuka | LESSON | GUITAR TAB',
     'Rape Me'),
    ('Nirvana (Unplugged) - "Oh Me" - Acoustic Guitar Lesson (w/Tabs)',
     'Oh Me'),
    ('Nirvana (Unplugged) - Lake Of Fire - Acoustic Guitar Lesson (w/Tabs)',
     'Lake Of Fire'),
    ('Nirvana - Blew - Grunge Guitar Lesson (w/Tabs)',
     'Blew'),
    ('Drain You Nirvana Guitar Tab Cover Lesson Tutorial',
     'Drain You'),
    ('Plateau Nirvana Chords Guitar Tab | Guitar Chords | Guitar Lesson also by Meat Puppets',
     'Plateau'),
    ('Nirvana - Territorial Pissings |Guitar Cover| |Tab|',
     'Territorial Pissings'),
    ('How To Play Nirvana - \u201cServe the Servants\u201d The RIGHT Way (with Guitar Tab)',
     'Serve the Servants'),
    ('Nirvana - School | Guitar Tabs Tutorial',
     'School'),
    ('Nirvana - Lounge Act (guitar cover with tabs & chords)',
     'Lounge Act'),
    ('On A Plain Nirvana Guitar Tab Cover Lesson Tutorial',
     'On A Plain'),
    ('\u3010NIRVANA\u3011[ Dumb ] cover Dotti Brothers | LESSON | GUITAR TAB',
     'Dumb'),
    ('Nirvana - Scentless Apprentice (Guitar Cover with TAB)',
     'Scentless Apprentice'),
    ('Nirvana Mexican Seafood Guitar Lesson Chords and Tab Tutorial',
     'Mexican Seafood'),
    ('How to play SAPPY by NIRVANA (Easy Guitar TAB)',
     'Sappy'),
    ('Stay Away Nirvana Guitar Tab Cover Lesson Tutorial',
     'Stay Away'),
    ('Nirvana Negative Creep Guitar Chords Lesson & Tab Tutorial',
     'Negative Creep'),
    ('How to play DIVE by NIRVANA (Easy Guitar TAB)',
     'Dive'),
    ('Nirvana Aneurysm Guitar Lesson / Guitar Tabs / Guitar Tutorial / Guitar Chords / Guitar Cover',
     'Aneurysm'),
    ('Sliver Nirvana Guitar Tab Cover Lesson Tutorial',
     'Sliver'),
]


def norm(s):
    s = re.sub(r'[\u2018\u2019\u201c\u201d]', "'", s)
    return re.sub(r'\s+', ' ', s).strip().lower()


def main():
    cands = json.load(open(os.path.join(R, '_b25_nirvana.json'), encoding='utf-8'))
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
            'out': 'out_gz/Nirvana-%s.png' % re.sub(r"[^A-Za-z0-9]+", '-', song).strip('-'),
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
    json.dump(out, open(os.path.join(R, '_b25_manifest.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\n-> _b25_manifest.json')


if __name__ == '__main__':
    main()
