"""b27a_scan2.py - exact-seek scan: is the TAB strip on screen, and how clean is it?

    py -3.14 b27a_scan2.py <ID> <band_top> <band_bottom> <t1> <t2> ...

The probe frame index does NOT equal the timestamp, so every candidate has to
be checked with the same `-ss` seek the builder uses.  Prints the staff-line
y positions found in the frame (empty = no TAB on screen) plus the mid-grey
bleed fraction of the band (video showing through the semi-transparent TAB).
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image


def analyse(video, t, y0, y1):
    out = 'frames/_scan2_%s_%s.png' % (os.path.basename(video), t)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', t, '-i', video,
                    '-frames:v', '1', '-vf', 'crop=%d:%d:0:%d' % (1920, y1 - y0, y0),
                    out], check=True, capture_output=True)
    a = np.asarray(Image.open(out).convert('L'))
    os.remove(out)
    bright = a[:, 80:] > 90
    counts = bright.sum(axis=1)
    thr = (1920 - 80) * 0.45
    rows, y = [], 0
    while y < a.shape[0]:
        if counts[y] > thr:
            s = y
            while y < a.shape[0] and counts[y] > thr:
                y += 1
            rows.append(y0 + (s + y - 1) // 2)
        else:
            y += 1
    mid = ((a > 12) & (a < 88)).mean()
    return rows, mid


def main():
    vid = sys.argv[1]
    y0, y1 = int(sys.argv[2]), int(sys.argv[3])
    for t in sys.argv[4:]:
        rows, mid = analyse('dl/%s.mp4' % vid, t, y0, y1)
        tag = 'TAB' if len(rows) >= 6 else '   '
        print('%6s  %s  lines=%s  bleed=%.4f' % (t, tag, rows if len(rows) < 12 else rows[:12], mid))


if __name__ == '__main__':
    main()
