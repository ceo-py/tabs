# -*- coding: utf-8 -*-
"""Find Guns N' Roses lessons whose title names the song but not the artist.

A title like "Sweet Child O' Mine | Guitar Cover Tab | ... | Guns N' Roses" is
caught by the artist scan; this one looks for the G&R song names and then
checks the artist segment of the title.
"""
import csv
import json
import re

ART = re.compile(r"guns\s*(?:n'?|and|&)\s*roses|\bgnr\b", re.I)
SONGS = [
    'Sweet Child', 'Paradise City', 'November Rain', 'Civil War', 'Rocket Queen',
    'Coma', '14 Years', 'Dead Horse', 'Bad Obsession', 'Pretty Tied Up',
    'Locomotive', 'Get In The Ring', 'Shotgun Blues', 'Black Queen',
    'Crazy Mary', "You're Crazy", 'Patience', 'Nightrain', 'Yesterdays',
    'Yesterday', 'My Michelle', 'Brownstone', 'I Used To Love Her',
    'You Could Be Mine', "Since I Don't Have You", 'Right Next Door',
    'Live And Let Die', "It's So Easy", 'Anything Goes', 'Think About You',
    'Out Ta Get Me', 'Appetite', 'Knockin', 'Wild Horses', 'Rosie',
    'Open Fire', 'Cold Wind', 'This Is Love', 'The Garden', "You're In Love",
    'Black Leather', 'Monkey', 'Greedy', 'Deadhorse', 'Violence', 'Shotgun',
    'Breakdown', 'Anything', 'Heart', 'Road', 'Faded', 'Shadow',
]

have = set()
try:
    for c in json.load(open('_b28_gnr.json', encoding='utf-8')):
        have.add(c['id'])
except FileNotFoundError:
    pass

seen = set()
for r in csv.DictReader(open('_channels_all_videos.csv', encoding='utf-8')):
    if 'TAB' not in r['flags'].split():
        continue
    m = re.search(r'v=([\w-]{11})', r['url'])
    if not m:
        continue
    vid = m.group(1)
    if vid in seen:
        continue
    t = r['title']
    hits = [s for s in SONGS if s.lower() in t.lower()]
    if not hits:
        continue
    seen.add(vid)
    # the artist of the title is normally one of the " - " separated parts
    parts = [p.strip() for p in re.split(r'\s[-–—|]\s', t)]
    artist = next((p for p in parts if ART.search(p)), '')
    if vid in have:
        continue
    print('%-12s %-64s %-24s %-6s %s' % (vid, t[:64], r['channel'][:24],
                                        'GNR' if artist else '?',
                                        ','.join(hits[:3])))
