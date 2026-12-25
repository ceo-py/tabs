# -*- coding: utf-8 -*-
"""The list of the groups that are still open, ordered by how many tabs are left.

The artist of a research video is read from the title with the channel's own
pattern ("Song - Artist - cue", "Artist - Song | cue", "Song | (c)Artist |",
"【Artist】[...]"), and the artist name has to MATCH a title part - the old
parser searched the whole title for a known band name and put "Heart" on
Nirvana's "Heart Shaped Box" and Whitesnake's "Straight For The Heart".

One card per song: the number that matters is how many SONGS of the group are
still without a card, not how many videos exist.

    py -3.14 _b29_list.py
"""
import csv
import json
import os
import re
import unicodedata
from collections import defaultdict

R = os.path.dirname(os.path.abspath(__file__))
import _artists_per_channel as A

WORD = re.compile(r"[a-z0-9]+")
CUE_WORDS = (r"tab|tabs|guitar|bass|lesson|lessons|tutorial|cover|chords?|"
             r"strumming|how|to|play|playing|by|full|breakdown|version|official|"
             r"audio|hd|mv|remastered|instrumental|performance|session|demo|screen|"
             r"fingerstyle|beginner|intermediate|super|easy|all|levels|for|and|with|"
             r"that|these|song|is|are|no|not|my|me|you|your|it|of|on|in|a|i|"
             r"like|what|will|be|we|us|they|he|she|his|her|sheet|music|melody|"
             r"chords|lyrics|original|song|album|version|transcript|solo|lead")
CUE = re.compile(r"\b(" + CUE_WORDS + r")\b", re.I)
HAS_CUE = re.compile(r"guitar|bass|tab|lesson|tutorial|cover|chord|fingerstyle|play", re.I)

NOT_A_SONG = re.compile(
    r"backing\s*track|\(\s*melody\s*\)|melody\s*~|bass\s*cover|bass\s*only|"
    r"bass\s*tabs?|chord\s*progression|top\s*\d+|riffs?\b|reaction|"
    r"play\s*along\s*bass|guitar\s+backing\s+track", re.I)

STOP = {"the", "a", "of", "and", "in"}

# one band = one entry: the corpus spells the same band in several ways
ALIAS = {
    'rhcp': 'red hot chili peppers',
    'rage against machine': 'rage against the machine',
    'sum': 'sum 41',
    'teenage bottle rocket': 'teenage bottlerocket',
    'ac dc cd': 'ac dc',
    'acdc': 'ac dc',
    'guns n roses': 'guns n roses',
    'zombie': 'the zombies',
    'beatles': 'beatles',
    'smashing pumpkins': 'smashing pumpkins',
    'offspring': 'offspring',
    'creedence clearwater revival': 'creedence clearwater revival',
}

# a title cue is never an artist
NOT_ARTIST = re.compile(
    r"guitar|tab\b|vln|violin|whistle|bass|instrumental|cover|lesson|tutorial|"
    r"ukulele|piano|music|song|play|reel|folk|christmas|carol|score|sheet|"
    r"lesson|backing|melody|transcript|tabs", re.I)

# channels that are not guitar lessons
SKIP_CHANNELS = {
    'Fiddling with my Whistle',   # violin / tin whistle
    'Stanley 4-string',            # bass
    'Super Easy Bass',             # bass
    'Nuson B-Track',               # bass
}


def toks(s):
    return WORD.findall((s or '').lower())


def seq_in(seq, sub):
    """True if sub (list) appears as a contiguous subsequence of seq (list)."""
    n, m = len(seq), len(sub)
    if m == 0 or m > n:
        return False
    first = sub[0]
    for i in range(n - m + 1):
        if seq[i] == first and seq[i:i + m] == sub:
            return True
    return False


def norm(s):
    s = unicodedata.normalize('NFC', s or '').strip().lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[4:] if s.startswith('the ') else s


def clean(s):
    s = re.sub(r"^[\u00a9\u266a\u266b]+", "", s or '').strip()
    s = re.sub(r"[()\[\]{}]", " ", s)
    s = re.sub(r"\s+", " ", s).strip(" -|,.")
    return s


def split_parts(t):
    out = []
    for p in re.split(r"\s*[\-\u2013\u2014]\s*|\s*\|\s*|\s+~\s+", t or ''):
        p = clean(p)
        if p:
            out.append(p)
    return out


def song_of(title, artist):
    t = title
    if artist:
        i = t.lower().find(artist.lower())
        if i >= 0:
            t = t[:i] + ' ' + t[i + len(artist):]
    t = re.sub(r"^\(\s*[^)]*\)\s*", "", t)
    t = re.sub(r"\s*\|\s*.*$", "", t)
    t = CUE.sub(" ", t)
    t = re.sub(r"[()\[\]{}]", " ", t)
    t = re.sub(r"\s+", " ", t).strip(" -|,.&")
    return t


def artist_of(channel, title, parts, vocab, global_set):
    # 1) "| (c)Artist |"        (Mike Atsushi)
    m = re.search(r"\|\s*(?:\u00a9)?\s*([^|]{2,40})\s*\|", title)
    if m:
        a = clean(m.group(1))
        if a and not HAS_CUE.search(a) and not NOT_ARTIST.search(a):
            return a
    # 2) Dotti: 【ARTIST】
    m = re.search(r"[【\[]([^】\]]{2,40})[】\]]", title)
    if m:
        a = clean(m.group(1))
        if a and not NOT_ARTIST.search(a):
            return a
    # 3) "by ARTIST"
    m = re.search(r"\bby\s+([^-–—|]{2,40})", title, re.I)
    if m:
        a = clean(m.group(1))
        if a:
            return a
    # 4) a title part that IS an artist of this channel (or a known band)
    for p in sorted(parts, key=len, reverse=True):
        if norm(p) in vocab and not NOT_ARTIST.search(p):
            return p
    for p in sorted(parts, key=len, reverse=True):
        if norm(p) in global_set and not NOT_ARTIST.search(p):
            return p
    # 5) "Song - Artist - cue"
    if len(parts) >= 3 and HAS_CUE.search(parts[-1]):
        return parts[1] if not NOT_ARTIST.search(parts[1]) else ''
    # 6) two parts: the artist is the one that is a name, the other the song
    if len(parts) == 2:
        if HAS_CUE.search(parts[0]) and not HAS_CUE.search(parts[1]):
            return parts[1] if not NOT_ARTIST.search(parts[1]) else ''
        if not HAS_CUE.search(parts[0]) and HAS_CUE.search(parts[1]):
            return parts[0] if not NOT_ARTIST.search(parts[0]) else ''
        return parts[0] if not NOT_ARTIST.search(parts[0]) else ''
    # 7) leading words: "Artist Song Guitar Lesson ..."
    words = title.split()
    for n in (1, 2, 3):
        cand = clean(' '.join(words[:n]))
        if norm(cand) in vocab or norm(cand) in global_set:
            return cand
    return ''


def initials(k):
    return ''.join(w[0] for w in k.split() if w)


def build_aliases(keys):
    """fold the spellings of one band into one key

    * the explicit table above
    * an abbreviation that spells the initials of the full name (RHCP)
    * a short prefix of a longer name (sum -> sum 41)
    """
    alias = dict(ALIAS)
    keys = set(keys)
    for k in keys:
        for other in keys:
            if other == k or len(other) < 4:
                continue
            if initials(other) == k and len(k) >= 3:
                alias[k] = other
            elif len(k) <= 4 and other.startswith(k + ' '):
                alias[k] = other
    return alias


def canonical(key, alias):
    seen = set()
    while key in alias and key not in seen:
        seen.add(key)
        key = alias[key]
    return key


def main():
    vocab = defaultdict(set)
    for r in csv.DictReader(open(os.path.join(R, '_artists_per_channel.csv'),
                                 encoding='utf-8')):
        vocab[r['channel']].add(norm(r['artist']))
    global_set = {norm(a) for a in A.ARTISTS}

    cards = json.load(open(os.path.join(R, 'songs.json'), encoding='utf-8'))
    pub = []
    for s in cards:
        ct = toks(s.get('title', ''))
        at = [t for t in toks(s.get('artist', '')) if t not in STOP]
        if ct:
            pub.append((at, ct))

    rows_all = []
    with open(os.path.join(R, '_channels_all_videos.csv'), encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            if 'TAB' not in (r['flags'] or ''):
                continue
            if r['channel'] in SKIP_CHANNELS:
                continue
            title = r['title']
            if NOT_A_SONG.search(title):
                continue
            parts = split_parts(title)
            a = artist_of(r['channel'], title, parts, vocab[r['channel']], global_set)
            if not a:
                continue
            song = song_of(title, a)
            if not song:
                continue
            rows_all.append({'artist': a, 'song': song, 'channel': r['channel'],
                             'title': title, 'id': r['url'].rsplit('v=', 1)[-1]})

    # which of them already have a card (strict: artist AND song in the title)
    for r in rows_all:
        t = set(toks(r['title']))
        hit = False
        for at, ct in pub:
            if not all(w in t for w in ct):
                continue
            if at and not (all(w in t for w in at) or max(at, key=len) in t):
                continue
            hit = True
            break
        r['published'] = hit

    alias = build_aliases({norm(r['artist']) for r in rows_all})
    per = defaultdict(lambda: defaultdict(list))
    for r in rows_all:
        per[canonical(norm(r['artist']), alias)][norm(r['song'])].append(r)

    out = []
    for ak, songs in per.items():
        left = [v for k, v in songs.items() if not any(x['published'] for x in v)]
        if not left:
            continue
        spell = defaultdict(int)
        for v in songs.values():
            for x in v:
                spell[x['artist']] += 1
        # an abbreviation (RHCP) must not win over the full name
        abbrev = {a for a in spell
                  if any(initials(norm(b)) == norm(a) for b in spell if b != a)}
        pool = {a: n for a, n in spell.items() if a not in abbrev} or spell
        name = max(pool, key=lambda a: (pool[a], len(a)))
        out.append({'artist': name, 'left': len(left),
                    'songs': sorted(x[0]['song'] for x in left),
                    'channels': sorted({x['channel'] for v in left for x in v}),
                    'videos': len(left)})
    out.sort(key=lambda r: (-r['left'], r['artist'].lower()))

    lines = ['# Останали групи — подредени по най-много табове', '',
             'Генерирано с `py -3.14 _b29_list.py`.', '',
             'Броят е **колко песни на групата още нямат карта** (една карта на песен).', '',
             '| # | Група | остават | канали |',
             '|---|---|---|---|']
    for i, r in enumerate(out, 1):
        lines.append('| %d | %s | %d | %d |' % (i, r['artist'], r['left'], len(r['channels'])))
    lines += ['', '**общо: %d групи, %d песни без карта**'
              % (len(out), sum(r['left'] for r in out))]
    open(os.path.join(R, 'ARTISTS-REMAINING.md'), 'w', encoding='utf-8').write(
        '\n'.join(lines) + '\n')
    with open(os.path.join(R, '_b29_list.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)

    print('групи с останали уроци: %d   песни без карта: %d'
          % (len(out), sum(r['left'] for r in out)))
    for i, r in enumerate(out[:45], 1):
        print('%3d. %-30s %-4d  (%s)' % (i, r['artist'][:30], r['left'],
                                        ', '.join(r['channels'][:2])))


if __name__ == '__main__':
    main()
