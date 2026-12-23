"""b23d_chords.py - private chord/strumming reader (namespace b23d).

Reads the chord names and the strumming row off a TAB sheet by locating the
compact dark text blobs (connected components) and OCR-ing them row by row.
Staff lines are long horizontal components and are filtered out, so only the
chord names / strumming letters survive.

Usage:
  py -3.14 b23d_chords.py <video> <t> <x> <y> <w> <h>     # sheet region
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


def ocr_arr(arr):
    result, _ = get_engine()(arr)
    return result or []


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    video, t = sys.argv[1], float(sys.argv[2])
    x, y, w, h = (int(a) for a in sys.argv[3:7])
    out = 'frames/b23d_chordtmp.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), out],
                   check=True, capture_output=True)
    img = cv2.imread(out)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # dark text -> 255
    _, mask = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY_INV)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, 8)
    comps = []
    for i in range(1, n):
        cx, cy, cw, ch, area = stats[i]
        # chord-name blobs: compact, not long staff lines
        if cw <= 260 and ch <= 90 and area >= 40:
            comps.append([cx, cy, cw, ch, area, i])
    if not comps:
        print('(no compact blobs)')
        return
    # group into rows by vertical proximity of centres
    comps.sort(key=lambda c: c[1])
    rows = []
    for c in comps:
        if rows and abs(c[1] - rows[-1]['cy']) <= 30:
            rows[-1]['comps'].append(c)
        else:
            rows.append({'cy': c[1], 'comps': [c]})
    rows.sort(key=lambda r: r['cy'])
    for r in rows:
        cs = sorted(r['comps'], key=lambda c: c[0])
        x0 = min(c[0] for c in cs)
        x1 = max(c[0] + c[2] for c in cs)
        y0 = min(c[1] for c in cs)
        y1 = max(c[1] + c[3] for c in cs)
        pad = 6
        x0 = max(0, x0 - pad); y0 = max(0, y0 - pad)
        x1 = min(img.shape[1], x1 + pad); y1 = min(img.shape[0], y1 + pad)
        crop = mask[y0:y1, x0:x1]
        crop = cv2.resize(crop, (crop.shape[1] * 2, crop.shape[0] * 2),
                          interpolation=cv2.INTER_LANCZOS4)
        res = ocr_arr(crop)
        texts = ' '.join(t_[1] for t_ in res)
        print('row y=%d..%d  x=%d..%d  ->  %s' % (y0, y1, x0, x1, texts))


if __name__ == '__main__':
    main()
