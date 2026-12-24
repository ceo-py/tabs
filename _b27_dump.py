# -*- coding: utf-8 -*-
"""Dump every Linkin Park candidate: raw title, channel, flags, views."""
import json
import os

R = os.path.dirname(os.path.abspath(__file__))
cands = json.load(open(os.path.join(R, '_b27_linkin_park.json'), encoding='utf-8'))
rows = sorted(((c.get('views', 0), c['id'], c['channel'], c.get('flags', ''),
                c['title']) for c in cands), key=lambda r: -r[0])
for v, i, ch, fl, t in rows:
    print('%9d | %-24s | %-10s | %s' % (v, ch[:24], fl, t))
