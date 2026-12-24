"""b28b_check.py - machine check of the b28b namespace only.

Reuses the shared _b28_check_all helpers (not modified) but runs only over
b28b_spec/ and calls tesseract with utf-8 + errors='replace', because the
shared driver dies on a non-ascii note (cp1252 decode error).

    py -3.14 b28b_check.py
"""
import glob
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _b28_check_all as shared

ROOT = os.path.dirname(os.path.abspath(__file__))
TESS = shared.TESS


def ocr(im, psm=7, invert=False):
    if not os.path.exists(TESS):
        return ''
    a = np.asarray(im.convert('L'))
    if invert:
        a = 255 - a
    tmp = os.path.join(ROOT, 'frames', '_b28b_check_tmp.png')
    Image.fromarray(a).save(tmp)
    r = subprocess.run([TESS, tmp, 'stdout', '--psm', str(psm)],
                       capture_output=True, text=True, encoding='utf-8',
                       errors='replace')
    return (r.stdout or '').strip()


def main():
    total = bad = 0
    for f in sorted(glob.glob(os.path.join(ROOT, 'b28b_spec', '*.json'))):
        spec = json.load(open(f, encoding='utf-8'))
        name = os.path.basename(f)
        total += 1
        problems = []
        if spec.get('diagram') not in ('LETTERS', 'DIAGRAM', 'NONE'):
            problems.append('diagram=%r' % spec.get('diagram'))
        for p in spec.get('panels', []):
            probs, _ = shared.check_panel(os.path.join(ROOT, p['png']),
                                          p['bbox'], p.get('zoom', 1))
            problems += ['%s: %s' % (os.path.basename(p['png']), x)
                         for x in probs]
        card_path = os.path.join(ROOT, spec['out'])
        if not os.path.exists(card_path):
            problems.append('card PNG missing: %s' % spec['out'])
        else:
            card = Image.open(card_path).convert('RGB')
            W, H = card.size
            ch = spec.get('subtitle', '').split('·')[-1].strip()
            arr = np.asarray(card.convert('L')).astype(np.int32)
            band = arr[H - 160:H - 40, int(W * 0.55):W - 30]
            rows = [i for i in range(band.shape[0])
                    if (band[i] > 60).sum() > 3]
            ctxt = ''
            if rows:
                y0 = H - 160 + rows[0] - 4
                y1 = H - 160 + rows[-1] + 5
                ctxt = ocr(card.crop((int(W * 0.55), y0, W - 30, y1)), 7,
                           invert=True)
            if ch and ch.replace(' ', '') not in ctxt.replace(' ', ''):
                print('  WARN %-18s footer channel "%s" not read (ocr "%s")'
                      % (name, ch, ctxt[:40]))
            note = ocr(card.crop((0, H - 280, W, H - 30)), 6, invert=True)
            if not note.strip():
                problems.append('note OCR empty')
        if problems:
            bad += 1
            print('PROBLEM %-22s %s' % (name, '; '.join(problems)))
        else:
            print('OK       %-22s %d panels' % (name, len(spec.get('panels', []))))
    print('\n%d specs checked, %d with problems' % (total, bad))


if __name__ == '__main__':
    main()
