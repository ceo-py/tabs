"""b27c_measure.py - find the black TAB strip geometry of a Dotti Brothers frame.

    py -3.14 b27c_measure.py <ID> [t]

Extracts the frame with the SAME -ss seek the builder uses, then reports the
horizontal staff lines (rows with long bright runs) and the vertical extent of
the printable band, so a bbox can be drawn without guessing.
"""
import os
import subprocess
import sys

from PIL import Image
import numpy as np


def grab(vid, t):
    out = 'frames/b27c_%s/exact_%d.png' % (vid, int(t))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t,
                    '-i', 'dl/%s.mp4' % vid, '-frames:v', '1', out],
                   check=True, capture_output=True)
    return out


def main():
    vid = sys.argv[1]
    t = float(sys.argv[2]) if len(sys.argv) > 2 else 120.0
    path = grab(vid, t)
    im = Image.open(path).convert('RGB')
    a = np.asarray(im).astype(np.int16)
    h, w, _ = a.shape
    lum = a.max(axis=2)
    # "ink" = anything brighter than the black strip background
    ink = lum > 45
    # a staff line is a row whose ink spans most of the width in small runs
    rows = []
    for y in range(h):
        row = ink[y]
        # longest run of consecutive ink pixels
        best = run = 0
        for v in row:
            run = run + 1 if v else 0
            best = max(best, run)
        rows.append(best)
    rows = np.array(rows)
    long_rows = [y for y in range(h) if rows[y] > w * 0.55]
    print('%s t=%s  size=%dx%d  long-run rows: %s' % (vid, t, w, h, long_rows))
    # ink profile of the lower half, sampled every 10 rows
    for y in range(h - 400, h, 4):
        print('  y=%4d  ink%%=%5.1f  maxrun=%4d' % (y, 100.0 * ink[y].mean(), rows[y]))


if __name__ == '__main__':
    main()
