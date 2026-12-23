# -*- coding: utf-8 -*-
"""One unified performer list for every channel.

The corpus metadata names the same artist differently in every channel
("KISS" / "Kiss", "Beatles" / "The Beatles", "Me" / ...), so the names are
normalised before they are merged:

  * NFC (the channel list holds one artist in two Unicode forms)
  * case folded
  * a leading "The " dropped ("The Beatles" and "Beatles" are one artist)
  * an explicit alias table for the pairs that stay apart

Sources:
  _artists_per_channel.csv   every artist of the 95 measured channels
  songs.json                 the cards we published (442)
  REMAINING-LESSONS.md       the GZ2H queue that still has to be built

    py -3.14 _b24_allartists.py
"""
import csv
import json
import os
import re
import unicodedata
from collections import Counter, defaultdict

R = os.path.dirname(os.path.abspath(__file__))

# artists the metadata keeps apart on purpose
ALIASES = {
    'taylor swift bon iver': 'taylor swift',
    'noah cyrus pj harding': 'noah cyrus',
    'marshmello youngblud': 'marshmello',
    'yungblud': 'marshmello',
    'post malone swae lee': 'post malone',
    'shawn mendes camila cabello': 'shawn mendes',
    'the beatles standard tuning': 'the beatles',
    'p!nk': 'pink',
    'the last of us part ii': 'the last of us',
    'the last of us theme': 'the last of us',
    'war is over john lennon': 'john lennon',
    'aladdin mena massoud naomi scott': 'aladdin',
    'aladdin zayn & zhavia ward': 'aladdin',
    'seether & amy lee': 'seether',
    'marshmello & bastille': 'marshmello',
    'live in la intro john mayer': 'john mayer',
    'soundgarden chris cornell': 'soundgarden',
    'lil nas x billy ray cyrus': 'lil nas x',
    'marcus mumford major lazer': 'marcus mumford',
    'luis fonsi feat justin bieber': 'luis fonsi',
    'logic & alessia cara': 'logic',
    'martin garrix dua lipa': 'martin garrix',
    'surf mesa madison beer': 'surf mesa',
    'the chainsmokers kelsea ballerini': 'the chainsmokers',
    'zayn feat sia': 'zayn',
    'zach bryan feat. kacey musgraves': 'zach bryan',
    'rhcp': 'red hot chili peppers',
    'sum': 'sum 41',
}


def key(name):
    s = unicodedata.normalize('NFC', name).strip().casefold()
    s = re.sub(r'\s+', ' ', s)
    if s in ALIASES:
        return ALIASES[s]
    if s.startswith('the '):
        s = s[4:]
    return s


def display(name):
    """the artist label the cards use - the longest, most explicit variant"""
    return unicodedata.normalize('NFC', name).strip()


def gz2h_queue():
    out = []
    path = os.path.join(R, 'REMAINING-LESSONS.md')
    for line in open(path, encoding='utf-8'):
        if not line.startswith('| '):
            continue
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(c) >= 6 and c[0].isdigit():
            out.append({'artist': c[1], 'song': c[2], 'id': c[4].strip('`')})
    return out


def main():
    art = defaultdict(lambda: {'names': Counter(), 'channels': set(),
                               'videos': 0, 'have': 0})
    for r in csv.DictReader(open(os.path.join(R, '_artists_per_channel.csv'),
                                 encoding='utf-8')):
        a = art[key(r['artist'])]
        a['names'][display(r['artist'])] += int(r['tab_videos'])
        a['channels'].add(r['channel'])
        a['videos'] += int(r['tab_videos'])
        a['have'] += int(r['have'])

    songs = json.load(open(os.path.join(R, 'songs.json'), encoding='utf-8'))
    cards = Counter(key(s['artist']) for s in songs)

    queue = defaultdict(list)
    for q in gz2h_queue():
        queue[key(q['artist'])].append(q)

    rows = []
    for k, a in art.items():
        name = a['names'].most_common(1)[0][0]
        left = a['videos'] - a['have']
        rows.append({'key': k, 'name': name, 'channels': a['channels'],
                     'videos': a['videos'], 'have': a['have'],
                     'cards': cards.get(k, 0),
                     'queue': queue.get(k, []),
                     'left': left})
    # the GZ2H queue may hold an artist the csv does not know
    for k, items in queue.items():
        if k not in art:
            rows.append({'key': k, 'name': display(items[0]['artist']),
                         'channels': {'GuitarZero2HeroExpress'},
                         'videos': len(items), 'have': 0,
                         'cards': cards.get(k, 0),
                         'queue': items, 'left': len(items)})

    rows.sort(key=lambda r: (-len(r['queue']), -r['left'], -r['videos'],
                             r['name'].lower()))

    lines = ['# Всички изпълнители — всички канали', '',
             'Генерирано с `py -3.14 _b24_allartists.py`.',
             'Имената са нормализирани (NFC, case-fold, без водещо „The “) и',
             'събраните в общ списък.', '',
             '| # | изпълнител | канали | tab видеа | карти | остават | в опашката |',
             '|---|---|---|---|---|---|---|']
    for i, r in enumerate(rows, 1):
        q = ', '.join('%s (%s)' % (x['song'], x['id']) for x in r['queue'])
        lines.append('| %d | %s | %s | %d | %d | %d | %s |'
                     % (i, r['name'], len(r['channels']), r['videos'],
                        r['cards'], r['left'], q))
    lines += ['', '**общо: %d изпълнителя, %d tab видеа, %d карти, %d остават**'
              % (len(rows), sum(r['videos'] for r in rows),
                 sum(r['cards'] for r in rows),
                 sum(r['left'] for r in rows))]
    open(os.path.join(R, 'ALL-ARTISTS.md'), 'w', encoding='utf-8').write(
        '\n'.join(lines) + '\n')

    print('изпълнители: %d   tab видеа: %d   карти: %d   остават: %d'
          % (len(rows), sum(r['videos'] for r in rows),
             sum(r['cards'] for r in rows), sum(r['left'] for r in rows)))
    print('\nтоп 40 по останали tab видеа:')
    top = sorted(rows, key=lambda r: (-r['left'], r['name'].lower()))[:40]
    for i, r in enumerate(top, 1):
        print('%2d. %-36s видеа=%-4d карти=%-3d остават=%-4d канали=%-2d опашка=%d'
              % (i, r['name'][:36], r['videos'], r['cards'], r['left'],
                 len(r['channels']), len(r['queue'])))


if __name__ == '__main__':
    main()
