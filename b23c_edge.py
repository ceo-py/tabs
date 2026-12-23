"""b23c_edge.py - report mean RGB per column for a row range, to locate the
left edge of the white tab sheet (and whether wood/diagram columns leak in).

Usage: py -3.14 b23c_edge.py <video> <t> <y0> <y1> [x0] [x1]
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image


def main():
    video, t = sys.argv[1], float(sys.argv[2])
    y0, y1 = int(sys.argv[3]), int(sys.argv[4])
    x0 = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    x1 = int(sys.argv[6]) if len(sys.argv) > 6 else 320
    tmp = 'frames/b23c_edge_tmp.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', tmp], check=True)
    a = np.asarray(Image.open(tmp).convert('RGB'))[y0:y1 + 1, x0:x1 + 1].astype(np.int32)
    mean = a.mean(axis=0)  # per column
    # classify columns: white sheet vs wood vs dark
    prev = None
    for i in range(mean.shape[0]):
        r, g, b = mean[i]
        if r > 200 and g > 200 and b > 200:
            cls = 'white'
        elif r > 90 and g > 60 and b < r - 20 and b < g - 10:
            cls = 'wood'
        else:
            cls = 'dark/other'
        if cls != prev:
            print('x=%d  rgb=(%.0f,%.0f,%.0f)  %s' % (x0 + i, r, g, b, cls))
            prev = cls


if __name__ == '__main__':
    main()
