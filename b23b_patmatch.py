"""b23b_patmatch.py - classify a strumming row against two reference rows.

    py -3.14 b23b_patmatch.py <video> <t1> <t2> <x> <y> <w> <h> <step> [end]

t1/t2 are two reference timestamps whose rows differ (e.g. the two variants a
video cycles through).  Every `step` seconds from 0 to `end` the row is
cropped and matched against both references; the closer one wins.

Prints a per-timestamp verdict and the tally.
"""
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image


def row(video, t, bbox, dark=False):
    x, y, w, h = bbox
    tmp = tempfile.mktemp(suffix='.png')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), tmp],
                   check=True, capture_output=True)
    a = np.asarray(Image.open(tmp).convert('L')).astype(np.int16)
    # a light sheet prints the pattern in grey on white, a dark overlay prints
    # it in light grey on near-black
    ink = (a > 60) if dark else (a < 245)
    return ink.astype(np.float32)


def main():
    video = sys.argv[1]
    t1, t2 = float(sys.argv[2]), float(sys.argv[3])
    bbox = [int(a) for a in sys.argv[4:8]]
    step = float(sys.argv[8])
    end = float(sys.argv[9]) if len(sys.argv) > 9 else 1e9
    dark = len(sys.argv) > 10 and sys.argv[10] == 'dark'
    r1, r2 = row(video, t1, bbox, dark), row(video, t2, bbox, dark)
    n1 = 0
    n2 = 0
    blank = 0
    out = []
    t = 0.0
    while t <= end:
        r = row(video, t, bbox, dark)
        if r.sum() < 50:
            blank += 1
            t += step
            continue
        d1 = float(np.abs(r - r1).sum())
        d2 = float(np.abs(r - r2).sum())
        if d1 <= d2:
            n1 += 1
            out.append('%g:A' % t)
        else:
            n2 += 1
            out.append('%g:B' % t)
        t += step
    print('A(t=%g)=%d  B(t=%g)=d%d  blank=%d' % (t1, n1, t2, n2, blank))
    print(' '.join(out))


if __name__ == '__main__':
    main()
