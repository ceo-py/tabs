"""b27d_scan.py - report frames where the bottom overlay band holds saturated
(coloured) pixels, i.e. a chord-name or title overlay rather than plain TAB.

    py -3.14 b27d_scan.py <ID> <y0> <y1>
"""
import os
import subprocess
import sys

from PIL import Image

import numpy as np


def main():
    vid, y0, y1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    out = 'frames/b27d_%s/scan' % vid
    os.makedirs(out, exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'dl/%s.mp4' % vid,
                    '-vf', 'fps=1', '-f', 'image2', os.path.join(out, 'f_%04d.png')],
                   check=True, capture_output=True)
    files = sorted(os.listdir(out))
    hits = []
    for i, f in enumerate(files):
        im = Image.open(os.path.join(out, f)).convert('RGB').crop((0, y0, 1920, y1))
        a = np.asarray(im).astype(int)
        mx = a.max(axis=2)
        mn = a.min(axis=2)
        sat = mx - mn
        n = int((sat > 60).sum())
        if n > 40:
            hits.append((i, n))
    print('frames scanned', len(files))
    print('saturated hits', hits[:40])


if __name__ == '__main__':
    main()
