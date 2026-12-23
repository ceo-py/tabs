"""b23a_readrow.py - read a chord row: split into glyph groups, render each as
compact ASCII + OCR, stacked, so a whole section's chords can be read at once.

Usage: py -3.14 b23a_readrow.py <png> [--band=y0,y1] [--gap=N] [--thresh=T]
Auto-detects the band if not given (first text band below the red bar).
"""
import os
import sys
import tempfile

import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

sys.stdout.reconfigure(encoding='utf-8')
ocr = RapidOCR()


def col_groups(dark, gap):
    colsum = dark.sum(axis=0)
    raw, start = [], None
    for i, v in enumerate(colsum > 0):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= 2:
                raw.append((start, i - 1))
            start = None
    if start is not None and len(colsum) - start >= 2:
        raw.append((start, len(colsum) - 1))
    merged = []
    for g in raw:
        if merged and g[0] - merged[-1][1] <= gap:
            merged[-1] = (merged[-1][0], g[1])
        else:
            merged.append(g)
    return merged


def ascii_block(sub, thresh):
    h, w = sub.shape
    cols = w
    rows = max(1, int(cols * h / w / 2))
    im = Image.fromarray(sub).resize((cols, rows), Image.LANCZOS)
    a = np.asarray(im)
    return '\n'.join(''.join('#' if v < thresh else '.' for v in r) for r in a)


def main():
    path = sys.argv[1]
    band = None
    gap = 14
    thresh = 150
    for a in sys.argv[2:]:
        if a.startswith('--band='):
            band = [int(v) for v in a[7:].split(',')]
        elif a.startswith('--gap='):
            gap = int(a[6:])
        elif a.startswith('--thresh='):
            thresh = int(a[9:])
    im = Image.open(path).convert('L')
    a = np.asarray(im)
    H, W = a.shape
    a = a.copy()
    a[:, :250] = 255  # blank the wood chord-diagram column (outside the sheet)
    if band is None:
        dark = a < thresh
        rows = dark.sum(axis=1)
        # chord text rows have many dark pixels (>20); thin staff lines have few
        cand, start = [], None
        for i in range(630, H):  # below the red section bar
            v = rows[i] > 20
            if v and start is None:
                start = i
            elif not v and start is not None:
                if 15 <= i - start <= 110 and start <= 800:
                    cand.append((start, i - 1))
                start = None
        if start is not None and H - start >= 15 and start <= 800:
            cand.append((start, H - 1))
        if not cand:
            print('no band found')
            return
        band = cand[0]  # first text band below the red bar = chord row
    y0, y1 = band
    # tighten vertical extent to the glyph rows
    dark = a[y0:y1 + 1] < thresh
    rowsum = dark.sum(axis=1)
    ry = [i for i, v in enumerate(rowsum) if v > 1]
    if ry:
        ty0, ty1 = y0 + ry[0], y0 + ry[-1]
    else:
        ty0, ty1 = y0, y1
    sub = a[ty0:ty1 + 1]
    gs = col_groups(sub < thresh, gap)
    gs = [g for g in gs if g[1] > 260]
    print('band y=%d-%d (glyphs y=%d-%d) groups=%s' % (y0, y1, ty0, ty1, gs))
    tmp = os.path.join(tempfile.gettempdir(), 'b23a_rr.png')
    for x0, x1 in gs:
        pad = 4
        cx0, cx1 = max(0, x0 - pad), min(W, x1 + pad)
        gsub = a[ty0:ty1 + 1, cx0:cx1]
        crop = Image.fromarray(gsub).resize((gsub.shape[1] * 4, gsub.shape[0] * 4),
                                            Image.LANCZOS)
        crop.save(tmp)
        result, _ = ocr(tmp)
        ocr_txt = ' '.join(t for _, t, s in result if float(s) >= 0.3) if result else ''
        print('--- x=%d-%d  OCR=%r' % (x0, x1, ocr_txt))
        print(ascii_block(gsub, thresh))
        print()


if __name__ == '__main__':
    main()
