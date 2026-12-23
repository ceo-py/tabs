# -*- coding: utf-8 -*-
"""Sanity check of the catalogue after an import: every card path is unique,
every card file exists, and the 26 cards of batch 22 are all in.

    py -3.14 _b22_verify.py
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.abspath(__file__))

cat = json.load(open(os.path.join(ROOT, 'songs.json'), encoding='utf-8'))
print('catalogue entries: %d' % len(cat))

cards = Counter(e['card'] for e in cat)
dupes = [c for c, n in cards.items() if n > 1]
print('duplicate card paths: %d %s' % (len(dupes), dupes[:5]))

missing = [e['card'] for e in cat
           if not os.path.exists(os.path.join(ROOT, e['card']))]
print('cards missing on disk: %d %s' % (len(missing), missing[:5]))

ids = Counter(e['id'] for e in cat)
dupe_ids = [i for i, n in ids.items() if n > 1]
print('duplicate ids: %d %s' % (len(dupe_ids), dupe_ids[:5]))

batch = json.load(open(os.path.join(ROOT, 'gz_batches', 'batch22.json'),
                       encoding='utf-8'))
by_id = {e['id']: e for e in cat}
miss = [r['id'] for r in batch if r['id'] not in by_id]
print('batch22 rows: %d   not in catalogue: %d %s' % (len(batch), len(miss), miss))
for r in batch:
    e = by_id.get(r['id'])
    if not e:
        continue
    if e['card'] != r['out'].replace('\\', '/'):
        print('  PATH MISMATCH %s  catalogue=%s  manifest=%s'
              % (r['id'], e['card'], r['out']))
    if e.get('channel') != r.get('source_channel'):
        print('  CHANNEL MISMATCH %s  catalogue=%r  manifest=%r'
              % (r['id'], e.get('channel'), r.get('source_channel')))

chans = Counter(e.get('channel') for e in cat)
print('\nchannels:')
for c, n in chans.most_common():
    print('  %-32s %d' % (c, n))
