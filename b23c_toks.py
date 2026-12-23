"""b23c_toks.py - print column text-groups (tokens) inside a row band.

Usage: py -3.14 b23c_toks.py <video> <t> <x> <y> <w> <h> [gap]
Prints each token's x-range and dark-pixel count.
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image


def main():
    video, t = sys.argv[1], float(sys.argv[2])
    x, y, w, h = (int(v) for v in sys.argv[3:7])
    gap = int(sys.argv[7]) if len(sys.argv) > 7 else 12
    tmp = 'frames/b23c_toks_tmp.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', tmp], check=True)
    a = np.asarray(Image.open(tmp).convert('L'))[y:y + h, x:x + w]
    dark = a < 120
    cols = dark.sum(axis=0)
    # tokens: runs of columns with >0 dark px, separated by >= gap empty cols
    runs = []
    start = None
    empt = 0
    for i, v in enumerate(cols):
        if v > 0:
            if start is None:
                start = i
            empt = 0
        else:
            if start is not None:
                empt += 1
                if empt >= gap:
                    runs.append((start, i - empt))
                    start = None
    if start is not None:
        runs.append((start, len(cols) - 1))
    for x0, x1 in runs:
        print('token x=%d-%d (w=%d) px=%d' % (x + x0, x + x1, x1 - x0 + 1,
              int(dark[:, x0:x1 + 1].sum())))


if __name__ == '__main__':
    main()
