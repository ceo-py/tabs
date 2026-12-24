"""b27a_scan.py - tell in which seconds of a video the TAB strip is on screen.

    py -3.14 b27a_scan.py <ID> [interval]

Scans the probe frames (frames/b27a_<ID>/p/p_NNNN.png) and reports, per frame,
whether the full 6-line dashed TAB staff is present and where its lines are.
The notation is only on screen for part of these videos, so the panel
timestamps must come from this map.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image


def rows_of(path, frac=0.45):
    a = np.asarray(Image.open(path).convert('L'))
    h, w = a.shape
    bright = a[:, 80:w] > 90
    counts = bright.sum(axis=1)
    thr = (w - 80) * frac
    rows, y = [], 0
    while y < h:
        if counts[y] > thr:
            s = y
            while y < h and counts[y] > thr:
                y += 1
            rows.append((s + y - 1) // 2)
        else:
            y += 1
    return rows


def main():
    vid = sys.argv[1]
    interval = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
    files = sorted(glob.glob('frames/b27a_%s/p/p_*.png' % vid))
    for i, f in enumerate(files):
        rows = rows_of(f)
        ok = 'STRIP' if len(rows) >= 6 else '     '
        print('%s t=%3.0fs  %s  lines=%s' % (ok, i * interval, os.path.basename(f),
                                             rows if len(rows) < 12 else rows[:12]))


if __name__ == '__main__':
    main()
