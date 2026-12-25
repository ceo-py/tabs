# -*- coding: utf-8 -*-
"""Semantic review of the b29 specs - the mistakes the machine audit misses.

  * a LETTERS card whose note says "not shown in the video"
  * a DIAGRAM card whose note lists real chord names (the legend would be lost)
  * a note that names a chord without a "Chords:" label
  * odd bbox, missing card, missing panel PNG
  * the 720p source without a zoom (the TAB would be too small to read)

    py -3.14 _b29_review.py
"""
import glob
import json
import os
import re

R = os.path.dirname(os.path.abspath(__file__))
SPEC_DIRS = ['b29a_spec', 'b29b_spec', 'b29c_spec', 'b29d_spec']
LOW_RES = {'qX-loEBDCCU'}          # 1280x720 only, no progressive 1080p

CHORD = re.compile(r'\b([A-G][#b]?(?:maj|min|m|sus|add|dim|aug)?\d*)\b')


def main():
    total = bad = 0
    for d in SPEC_DIRS:
        for f in sorted(glob.glob(os.path.join(R, d, '*.json'))):
            spec = json.load(open(f, encoding='utf-8'))
            total += 1
            name = os.path.basename(f)
            probs = []
            note = spec.get('note', '') or ''
            diagram = spec.get('diagram')
            chords_part = note.split('Strumming')[0]
            has_chords = 'not shown in the video' not in chords_part

            if diagram == 'LETTERS' and not has_chords:
                probs.append('LETTERS but the note lists no chords')
            if diagram == 'DIAGRAM' and has_chords:
                probs.append('DIAGRAM but the note lists chords -> no legend')
            if 'Chords:' not in note:
                probs.append('note has no "Chords:" label')
            for p in spec.get('panels', []):
                x, y, w, h = p['bbox']
                if x % 2 or y % 2 or w % 2 or h % 2:
                    probs.append('odd bbox in %s' % p['label'])
                png = os.path.join(R, p['png'])
                if not os.path.exists(png):
                    probs.append('panel PNG missing: %s' % p['png'])
                if os.path.splitext(name)[0] in LOW_RES and p.get('zoom', 1) == 1:
                    probs.append('720p source without zoom')
            out = os.path.join(R, spec.get('out', ''))
            if not os.path.exists(out):
                probs.append('card PNG missing: %s' % spec.get('out'))
            if probs:
                bad += 1
                print('PROBLEM %-22s %s' % (name, '; '.join(probs)))
            else:
                print('OK       %-22s %-8s %d panels  %s'
                      % (name, diagram, len(spec.get('panels', [])), spec.get('title', '')))
    print('\n%d specs reviewed, %d with semantic problems' % (total, bad))


if __name__ == '__main__':
    main()
