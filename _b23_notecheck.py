# -*- coding: utf-8 -*-
"""Check that the note of a card and the chords printed on its panels agree.

  * every chord named in the note must be visible on the card
  * every chord visible on the card must be named in the note

The panel chords are read with OCR (both polarities, because the overlay
layout prints white names on black).

    py -3.14 _b23_notecheck.py b22a_spec b23a_spec b23b_spec b23c_spec b23d_spec
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

from chord_extract import parse_chords

ROOT = os.path.dirname(os.path.abspath(__file__))
TESS = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
TMP = os.path.join(ROOT, 'frames', '_notecheck_tmp.png')

NAME = re.compile(
    r'^[A-G][#b]?(?:maj7|min|m|sus[24]?|add\d*|dim|aug|maj)?\d*'
    r'(?:\((?:[^)]*)\))?(?:/[A-G][#b]?(?:maj7|min|m)?\d*)?$')


def ocr(im):
    if not os.path.exists(TESS):
        return ''
    a = np.asarray(im.convert('L'))
    outs = []
    for inv in (False, True):
        arr = 255 - a if inv else a
        Image.fromarray(arr).save(TMP)
        for psm in (6, 11):
            r = subprocess.run([TESS, TMP, 'stdout', '--psm', str(psm)],
                               capture_output=True)
            outs.append(r.stdout.decode('utf-8', 'replace'))
    return '\n'.join(outs)


def panel_chords(im):
    text = ocr(im)
    found = []
    for tok in re.split(r'[^A-Za-z0-9#/()\-]+', text):
        t = tok.strip()
        if not t or len(t) > 12:
            continue
        if NAME.match(t):
            # a bare letter is a chord too (C, G, D) - but only when it is not
            # part of a word; OCR junk like "A13" is filtered by the caller
            if t not in found:
                found.append(t)
    return found


def norm(s):
    return re.sub(r'[^A-Za-z0-9]', '', s).upper()


def main():
    dirs = sys.argv[1:] or ['b22a_spec', 'b23a_spec', 'b23b_spec', 'b23c_spec',
                            'b23d_spec']
    bad = 0
    for d in dirs:
        folder = os.path.join(ROOT, d)
        if not os.path.isdir(folder):
            continue
        for f in sorted(os.listdir(folder)):
            if not f.endswith('.json'):
                continue
            spec = json.load(open(os.path.join(folder, f), encoding='utf-8'))
            note_chords = parse_chords(spec.get('note', ''))
            visible = []
            for p in spec.get('panels', []):
                path = os.path.join(ROOT, p['png'])
                if not os.path.exists(path):
                    continue
                for c in panel_chords(Image.open(path).convert('RGB')):
                    if c not in visible:
                        visible.append(c)
            vnorm = {norm(c): c for c in visible}
            nnorm = {norm(c): c for c in note_chords}
            missing = [c for c in note_chords
                       if norm(c) not in vnorm and norm(c.split('/')[0]) not in vnorm]
            extra = [c for c in visible
                     if norm(c) not in nnorm and norm(c.split('/')[0]) not in nnorm]
            if missing or extra:
                bad += 1
                print('%-22s %-18s' % (f[:-5], spec.get('title', '')))
                if missing:
                    print('    note chords not visible : %s' % ', '.join(missing))
                if extra:
                    print('    visible chords not in note: %s' % ', '.join(extra))
    print('\n%d specs with a note/panel mismatch' % bad)


if __name__ == '__main__':
    main()
