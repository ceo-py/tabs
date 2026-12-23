# -*- coding: utf-8 -*-
"""Dump every Nirvana candidate: raw title, extracted song, channel, views."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _b25_top import song_of  # noqa: E402

R = os.path.dirname(os.path.abspath(__file__))
cands = json.load(open(os.path.join(R, '_b25_nirvana.json'), encoding='utf-8'))
rows = []
for c in cands:
    if 'BASS' in c.get('flags', '').split():
        continue
    rows.append((c.get('views', 0), c['id'], c['channel'], c['title'], song_of(c['title'])))
rows.sort(key=lambda r: -r[0])
for v, i, ch, t, s in rows:
    print('%9d | %-24s | %s' % (v, ch[:24], t))
    print('          -> [%s]' % s)
