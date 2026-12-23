"""b23a_chords.py - read the chord-name row of a tab sheet frame.

Finds the chord row band, splits it into glyph groups, OCRs each group at
high scale, and prints the chord names left-to-right.

Usage: py -3.14 b23a_chords.py <png> [--band y0,y1] [--gap N] [--thresh T]
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

sys.stdout.reconfigure(encoding='utf-8')
ocr = RapidOCR()


def groups_of(dark, x_off, gap):
    colsum = dark.sum(axis=0)
    out, start = [], None
    for i, v in enumerate(colsum > 0):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= 3:
                out.append((x_off + start, x_off + i - 1))
            start = None
    if start is not None and len(colsum) - start >= 3:
        out.append((x_off + start, x_off + len(colsum) - 1))
    # merge groups closer than gap
    merged = []
    for g in out:
        if merged and g[0] - merged[-1][1] <= gap:
            merged[-1] = (merged[-1][0], g[1])
        else:
            merged.append(g)
    return merged


def main():
    path = sys.argv[1]
    band = None
    gap = 25
    thresh = 128
    for a in sys.argv[2:]:
        if a.startswith('--band='):
            y0, y1 = [int(v) for v in a[7:].split(',')]
            band = (y0, y1)
        elif a.startswith('--gap='):
            gap = int(a[6:])
        elif a.startswith('--thresh='):
            thresh = int(a[6:])
    im = Image.open(path).convert('L')
    a = np.asarray(im)
    H, W = a.shape
    if band is None:
        # auto: find the widest text band below y=624
        dark = a < thresh
        rows = dark.sum(axis=1)
        # chord row: band with moderate dark count, below the red bar
        y0 = 630
        cand = []
        start = None
        for i, v in enumerate(rows > 3):
            if v and start is None:
                start = i
            elif not v and start is not None:
                if i - start >= 20:
                    cand.append((start, i - 1))
                start = None
        if cand:
            # pick the band whose max dark is moderate (text, not staff line)
            band = max(cand, key=lambda b: int(rows[b[0]:b[1] + 1].max()))
    y0, y1 = band
    dark = a[y0:y1 + 1] < thresh
    gs = groups_of(dark, 0, gap)
    # drop the sheet left-edge artifact (x<250)
    gs = [g for g in gs if g[1] > 260]
    print('band y=%d-%d  groups=%s' % (y0, y1, gs))
    tmp = os.path.join(tempfile.gettempdir(), 'b23a_chords.png')
    for x0, x1 in gs:
        pad = 6
        crop = im.crop((max(0, x0 - pad), max(0, y0 - 8),
                        min(W, x1 + pad), min(H, y1 + 8)))
        crop = crop.resize((crop.size[0] * 4, crop.size[1] * 4), Image.LANCZOS)
        crop.save(tmp)
        result, _ = ocr(tmp)
        txt = ''
        if result:
            txt = ' '.join(t for _, t, s in result if float(s) >= 0.3)
        print('  x=%d-%d  %r' % (x0, x1, txt))


if __name__ == '__main__':
    main()
