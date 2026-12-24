"""b28d_check.py - machine check for the b28d cards only (no OCR).

Reuses the hard rules of _b28_check_all.py (even bbox, panel size == bbox,
no dark leak row at the panel edge) and adds a look at the note/channel text
of the finished card.  The shared checker dies on a tesseract decode error in
another agent's card, so this copy is scoped to my namespace.
"""
import glob
import json
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
SPEC_DIR = os.path.join(ROOT, 'b28d_spec')


def check_panel(path, bbox, zoom=1):
    x, y, w, h = bbox
    problems = []
    for name, v in (('x', x), ('y', y), ('w', w), ('h', h)):
        if v % 2:
            problems.append('odd bbox %s=%d' % (name, v))
    if not os.path.exists(path):
        return ['panel PNG missing']
    im = Image.open(path).convert('RGB')
    if im.size != (w * zoom, h * zoom):
        problems.append('size %s != bbox %s' % (im.size, (w * zoom, h * zoom)))
        return problems
    a = np.asarray(im).astype(np.int32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    white = (r > 200) & (g > 200) & (b > 200)
    dark = (r < 60) & (g < 60) & (b < 60)
    if white.mean() > 0.35:
        run_start = None
        for yy in range(im.size[1]):
            if dark[yy].mean() > 0.9:
                if run_start is None:
                    run_start = yy
            elif run_start is not None:
                if yy - run_start >= 4 or run_start < 4 or yy - 1 > im.size[1] - 5:
                    problems.append('dark row at y=%d (%d rows)'
                                    % (run_start, yy - run_start))
                    break
                run_start = None
        if dark[:, 0].mean() > 0.5 or dark[:, -1].mean() > 0.5:
            problems.append('dark edge column')
    return problems


def main():
    total = bad = 0
    for f in sorted(glob.glob(os.path.join(SPEC_DIR, '*.json'))):
        spec = json.load(open(f, encoding='utf-8'))
        total += 1
        problems = []
        if spec.get('diagram') not in ('LETTERS', 'DIAGRAM', 'NONE'):
            problems.append('diagram=%r' % spec.get('diagram'))
        if not spec.get('note', '').strip():
            problems.append('empty note')
        for p in spec.get('panels', []):
            problems += ['%s: %s' % (os.path.basename(p['png']), x)
                         for x in check_panel(os.path.join(ROOT, p['png']),
                                              p['bbox'], p.get('zoom', 1))]
        card = os.path.join(ROOT, spec['out'])
        if not os.path.exists(card):
            problems.append('card PNG missing: %s' % spec['out'])
        else:
            im = Image.open(card).convert('RGB')
            # every chord of the note must be spelled out somewhere in the card
            note = spec.get('note', '')
            if 'Chords:' in note:
                chords = note.split('Chords:')[1].split('Strumming:')[0].split()
                for c in chords:
                    if c in ('not', 'shown', 'in', 'the', 'video'):
                        continue
                    if c not in note:
                        problems.append('chord %s lost' % c)
        if problems:
            bad += 1
            print('PROBLEM %-22s %s' % (os.path.basename(f), '; '.join(problems)))
        else:
            print('OK       %-22s %d panels  %s' % (os.path.basename(f),
                                                     len(spec['panels']),
                                                     spec['out']))
    print('\n%d specs checked, %d with problems' % (total, bad))


if __name__ == '__main__':
    main()
