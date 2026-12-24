# -*- coding: utf-8 -*-
"""Check that every b28 bbox has even x, y, w and h (ffmpeg chroma grid).

    py -3.14 _b28_even.py
"""
import glob
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
SPEC_DIRS = ['b28a_spec', 'b28b_spec', 'b28c_spec', 'b28d_spec']

bad = 0
total = 0
for d in SPEC_DIRS:
    for f in sorted(glob.glob(os.path.join(ROOT, d, '*.json'))):
        spec = json.load(open(f, encoding='utf-8'))
        for p in spec.get('panels', []):
            total += 1
            x, y, w, h = p['bbox']
            if any(v % 2 for v in (x, y, w, h)):
                bad += 1
                print('ODD %-22s %-30s %s' % (os.path.basename(f), p['label'][:30], p['bbox']))
print('%d panels checked, %d with an odd value' % (total, bad))
