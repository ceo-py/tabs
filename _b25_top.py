# -*- coding: utf-8 -*-
"""Group the Nirvana videos by song and pick the top 25 by view count.

One card per song: for every song only the most viewed video is kept, the
songs we already have a card for are dropped, and the bass tab videos are
left out (this site publishes guitar lessons).

    py -3.14 _b25_top.py
"""
import json
import os
import re
from collections import Counter, defaultdict

R = os.path.dirname(os.path.abspath(__file__))

# the point where the song title ends and the channel's marketing begins
MARKERS = [
    'guitar cover', 'guitar tab', 'guitar tabs', 'guitar tutorial',
    'guitar lesson', 'guitarra cover', 'guitar best tab', 'best tab',
    'guitar tabs', 'tabs + chords', 'cover by', 'guitar lesson with tab',
    'guitar cover by', 'tutorial tabs', 'complete guitar', 'guitar tabs',
]
MARKER_RE = re.compile('|'.join(re.escape(m) for m in MARKERS), re.I)
# a parenthetical that only names the instrument or the recording
PAREN_QUAL = re.compile(r'\(([^)]*)\)')
INSTRUMENT_WORDS = {'bass', 'guitar', 'electric', 'acoustic', 'unplugged',
                    'tabs', 'tab', 'chords', 'chord', 'instrumental', 'demo',
                    'live', 'version', 'full', 'complete', 'tutorial',
                    'lesson', 'cover', 'the batman', 'song', 'songs'}
ARTIST_RE = re.compile(r'\bnirvana\b', re.I)
# emoji and pictographs the channels sprinkle into the titles
EMOJI = re.compile(
    '[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF'
    '\U0000FE0F\u200d]+')
# videos that are not a single song
NOT_A_SONG = re.compile(r'^\s*(top\s*\d+|\d+\s+songs|all\s+songs|best\s+of)',
                         re.I)


def song_of(title):
    t = EMOJI.sub(' ', title)
    t = t.replace('|', ' ').replace('【', ' ').replace('】', ' ')
    t = t.replace('[', ' ').replace(']', ' ').replace('’', "'")
    m = MARKER_RE.search(t)
    if m:
        t = t[:m.start()]
    # drop a parenthetical that only names the instrument / the recording
    def paren(mm):
        words = re.findall(r"[a-z']+", mm.group(1).lower())
        if words and all(w in INSTRUMENT_WORDS for w in words):
            return ' '
        return mm.group(0)
    t = PAREN_QUAL.sub(paren, t)
    # "Something In The Way - Nirvana THE BATMAN SONG" -> cut at the artist
    for sep in (' - ', ' -'):
        parts = t.split(sep)
        for i, p in enumerate(parts[1:], 1):
            if ARTIST_RE.search(p):
                t = sep.join(parts[:i])
                break
    t = re.sub(r'^\s*nirvana\s*-\s*', '', t, flags=re.I)
    t = re.sub(r'^\s*-\s*nirvana\s*', '', t, flags=re.I)
    t = re.sub(r'\s*nirvana\s*$', '', t, flags=re.I)
    t = re.sub(r'[-–—:,\s]+$', '', t)
    t = re.sub(r'\s+', ' ', t).strip(' -–—:,."\'')
    return t


def main():
    cands = json.load(open(os.path.join(R, '_b25_nirvana.json'), encoding='utf-8'))
    songs = json.load(open(os.path.join(R, 'songs.json'), encoding='utf-8'))
    have = {s['title'].lower() for s in songs
            if 'nirvana' in s['artist'].lower()}

    groups = defaultdict(list)
    bass = 0
    for c in cands:
        if 'BASS' in c.get('flags', '').split():
            bass += 1
            continue
        s = song_of(c['title'])
        if not s or len(s) < 2:
            continue
        groups[s].append(c)

    best = []
    for s, items in groups.items():
        items.sort(key=lambda c: -c.get('views', 0))
        best.append({'song': s, 'video': items[0], 'others': len(items) - 1,
                     'views': items[0].get('views', 0),
                     'alt': items[1]['id'] if len(items) > 1 else ''})
    best.sort(key=lambda r: -r['views'])

    print('videos %d (bass skipped %d)  ->  songs %d'
          % (len(cands), bass, len(groups)))
    print('already have: %s\n' % ', '.join(sorted(have)))
    print('--- top 50 songs by views ---')
    for i, r in enumerate(best[:50], 1):
        mark = 'HAVE' if r['song'].lower() in have else '    '
        print('%2d. %-36s %9d %s %-26s %s (+%d more)'
              % (i, r['song'][:36], r['views'], mark, r['video']['channel'][:26],
                 r['video']['id'], r['others']))

    todo = [r for r in best if r['song'].lower() not in have][:25]
    print('\n--- NEXT 25 (new songs) ---')
    for i, r in enumerate(todo, 1):
        print('%2d. %-36s %9d  %-26s %s'
              % (i, r['song'][:36], r['views'], r['video']['channel'][:26],
                 r['video']['id']))
    json.dump(todo, open(os.path.join(R, '_b25_top25.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\n-> _b25_top25.json')


if __name__ == '__main__':
    main()
