"""b23d_chordcells.py - glyph-cluster chord reader (namespace b23d).

Binarizes a sheet band, finds compact glyph components (filtering out the
long staff lines), groups nearby glyphs into chord-name clusters by x-gap,
then OCRs each cluster separately. Digit-only clusters (tab numbers) are
skipped. Prints one line per chord cluster with its absolute x position.

Usage: py -3.14 b23d_chordcells.py <video> <t> <y0> <y1> [x0 x1]
"""
import subprocess
import sys

import cv2
import numpy as np
from rapidocr_onnxruntime import RapidOCR

_engine = None


def get_engine():
    global _engine
    if _engine is None:
        _engine = RapidOCR()
    return _engine


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    video, t = sys.argv[1], float(sys.argv[2])
    y0, y1 = int(sys.argv[3]), int(sys.argv[4])
    x0, x1 = (int(a) for a in sys.argv[5:7]) if len(sys.argv) >= 7 else (244, 1920)
    out = 'frames/b23d_celltmp.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (x1 - x0, y1 - y0, x0, y0), out],
                   check=True, capture_output=True)
    gray = cv2.imread(out, cv2.IMREAD_GRAYSCALE)
    _, mask = cv2.threshold(gray, 135, 255, cv2.THRESH_BINARY_INV)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    glyphs = []
    for i in range(1, n):
        cx, cy, cw, ch, area = stats[i]
        # glyph-sized, not staff lines
        if 8 <= cw <= 90 and 15 <= ch <= 75 and area >= 18:
            glyphs.append((cx, cy, cw, ch))
    if not glyphs:
        print('(no glyph clusters)')
        return
    # cluster by x-gap <= 26 px within the same band
    glyphs.sort(key=lambda g: g[0])
    clusters = []
    cur = [glyphs[0]]
    for g in glyphs[1:]:
        if g[0] - (cur[-1][0] + cur[-1][2]) <= 26:
            cur.append(g)
        else:
            clusters.append(cur)
            cur = [g]
    clusters.append(cur)
    for cl in clusters:
        bx0 = min(g[0] for g in cl)
        by0 = min(g[1] for g in cl)
        bx1 = max(g[0] + g[2] for g in cl)
        by1 = max(g[1] + g[3] for g in cl)
        pad = 8
        crop = mask[max(0, by0 - pad):by1 + pad, max(0, bx0 - pad):bx1 + pad]
        crop = cv2.resize(crop, (crop.shape[1] * 4, crop.shape[0] * 4),
                          interpolation=cv2.INTER_LANCZOS4)
        res = get_engine()(crop)
        txt = ' '.join(r[1] for r in (res or []) if r)
        alpha = any(c.isalpha() for c in txt)
        print('x=%4d..%4d  y=%4d..%4d  %s  %s' % (
            x0 + bx0, x0 + bx1, y0 + by0, y0 + by1,
            'CHORD' if alpha else 'digit', txt))


if __name__ == '__main__':
    main()
