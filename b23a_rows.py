"""b23a_rows.py - row/column profile analysis of a video frame's tab sheet.

Usage: py -3.14 b23a_rows.py <png> [--x0 a --x1 b --y0 c --y1 d]
Prints horizontal bands of dark pixels (text/staff rows) within the window.
"""
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')


def main():
    path = sys.argv[1]
    x0, x1, y0, y1 = 0, None, 0, None
    for a in sys.argv[2:]:
        if a.startswith('--x0='):
            x0 = int(a[5:])
        elif a.startswith('--x1='):
            x1 = int(a[5:])
        elif a.startswith('--y0='):
            y0 = int(a[5:])
        elif a.startswith('--y1='):
            y1 = int(a[5:])
    im = Image.open(path).convert('L')
    a = np.asarray(im)
    H, W = a.shape
    x1 = x1 if x1 is not None else W - 1
    y1 = y1 if y1 is not None else H - 1
    sub = a[y0:y1 + 1, x0:x1 + 1]
    dark = sub < 128
    rows = dark.sum(axis=1)
    cols = dark.sum(axis=0)
    print('window x=%d..%d y=%d..%d' % (x0, x1, y0, y1))
    # row bands
    bands, start = [], None
    for i, v in enumerate(rows > 2):
        if v and start is None:
            start = i
        elif not v and start is not None:
            bands.append((y0 + start, y0 + i - 1, int(rows[start:i].max())))
            start = None
    if start is not None:
        bands.append((y0 + start, y0 + len(rows) - 1, int(rows[start:].max())))
    print('row bands (y0,y1,maxdark):')
    for b in bands:
        print('  ', b)
    # column bands within each row band
    for ry0, ry1, _ in bands:
        r = dark[ry0 - y0:ry1 - y0 + 1]
        cb, cs = [], None
        for i, v in enumerate(r.sum(axis=0) > 0):
            if v and cs is None:
                cs = i
            elif not v and cs is not None:
                cb.append((x0 + cs, x0 + i - 1))
                cs = None
        if cs is not None:
            cb.append((x0 + cs, x0 + x1))
        print('row %d-%d col groups: %s' % (ry0, ry1, cb[:40]))


if __name__ == '__main__':
    main()
