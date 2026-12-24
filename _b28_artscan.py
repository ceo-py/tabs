# -*- coding: utf-8 -*-
"""Show the Guns N' Roses coverage from the artist-level list."""
import csv
import re
from collections import Counter

A = re.compile(r"guns\s*(?:n'?|and|&)\s*roses|\bgnr\b", re.I)

rows = list(csv.DictReader(open('_artists_per_channel.csv', encoding='utf-8')))
print('columns:', list(rows[0].keys()))
hit = [r for r in rows if A.search(r.get('artist', '') or '')]
print('rows whose artist field matches G&R:', len(hit))
c = Counter((r['artist'], r.get('channel', '')) for r in hit)
for (a, ch), n in c.most_common(30):
    print('  %-24s %-28s %d' % (a, ch, n))
