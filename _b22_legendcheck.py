# -*- coding: utf-8 -*-
"""Check the two invariants of the chord legend:
  * a NONE card carries no chord data
  * a LETTERS card carries chord data

    py -3.14 _b22_legendcheck.py
"""
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))

cls = json.load(open(os.path.join(ROOT, 'chords_has_diagram.json'),
                     encoding='utf-8'))
chords = json.load(open(os.path.join(ROOT, 'chords.json'), encoding='utf-8'))
cat = json.load(open(os.path.join(ROOT, 'songs.json'), encoding='utf-8'))

bad_none = [c for c, v in cls.items() if v == 'NONE' and chords.get(c)]
bad_letters = [c for c, v in cls.items() if v == 'LETTERS' and not chords.get(c)]
no_class = [e['card'] for e in cat if e['card'] not in cls]
no_chords = [e['card'] for e in cat
             if not chords.get(e['card']) and cls.get(e['card']) != 'NONE'
             and cls.get(e['card']) != 'DIAGRAM']

print('classified: %d   with chords: %d' % (len(cls), len(chords)))
print('NONE cards carrying chords : %d %s' % (len(bad_none), bad_none[:5]))
print('LETTERS cards without chords: %d %s' % (len(bad_letters), bad_letters[:5]))
print('catalogue cards not classified: %d %s' % (len(no_class), no_class[:5]))
print('catalogue cards with no chord data and not NONE/DIAGRAM: %d %s'
      % (len(no_chords), no_chords[:5]))

shapes = json.load(open(os.path.join(ROOT, 'chord_shapes.json'), encoding='utf-8'))
missing = sorted({c for cs in chords.values() for c in cs
                  if c not in shapes and '/' not in c})
print('\nchords without a shape: %d %s' % (len(missing), missing[:15]))
