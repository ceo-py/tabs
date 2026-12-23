"""b23c_probe.py - print dark-text row bands inside a region of a frame.

Usage: py -3.14 b23c_probe.py <video> <t> <x> <y> <w> <h> [thresh]
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image


def main():
    video, t = sys.argv[1], float(sys.argv[2])
    x, y, w, h = (int(v) for v in sys.argv[3:7])
    thresh = int(sys.argv[7]) if len(sys.argv) > 7 else 120
    tmp = 'frames/b23c_probe_tmp.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', tmp], check=True)
    im = Image.open(tmp).convert('L')
    a = np.asarray(im)[y:y + h, x:x + w]
    dark = a < thresh
    rows = dark.sum(axis=1)
    # band boundaries
    bands = []
    start = None
    for i, v in enumerate(rows):
        if v > 3 and start is None:
            start = i
        elif v <= 3 and start is not None:
            if i - start >= 3:
                bands.append((start, i - 1))
            start = None
    if start is not None and len(rows) - start >= 3:
        bands.append((start, len(rows) - 1))
    print('frame %s t=%s region=(%d,%d,%d,%d)' % (video, t, x, y, w, h))
    for y0, y1 in bands:
        cols = dark[y0:y1 + 1].sum(axis=0)
        nz = np.nonzero(cols > 0)[0]
        print('  band y=%d-%d (h=%d)  x=%d-%d  px=%d' %
              (y + y0, y + y1, y1 - y0 + 1, x + int(nz[0]), x + int(nz[-1]), int(dark[y0:y1 + 1].sum())))


if __name__ == '__main__':
    main()
