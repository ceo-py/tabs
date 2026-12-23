"""b23b_strum2.py - read a GZ2H strumming row that is printed in light grey
on white (b23b_strum.py only handles dark ink).

  py -3.14 b23b_strum2.py <video> <t> <x> <y> <w> <h>

Prints the glyph sequence, e.g.  D-D-D-D-D-D-D-DU
"""
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image


def bands(flags, min_run=1):
    out, start = [], None
    for i, v in enumerate(flags):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= min_run:
                out.append((start, i - 1))
            start = None
    if start is not None and len(flags) - start >= min_run:
        out.append((start, len(flags) - 1))
    return out


def read(video, t, bbox):
    x, y, w, h = bbox
    tmp = tempfile.mktemp(suffix='.png')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), tmp],
                   check=True, capture_output=True)
    a = np.asarray(Image.open(tmp).convert('RGB')).astype(int)
    grey = a.min(axis=2)
    ink = grey < 245                       # grey or black glyphs on a white sheet
    cols = bands(ink.sum(axis=0) > 0, 1)
    out = []
    for x0, x1 in cols:
        sub = ink[:, x0:x1 + 1]
        rows = sub.sum(axis=1)
        ys = np.nonzero(rows)[0]
        if len(ys) < 4:
            continue
        gy0, gy1 = ys[0], ys[-1]
        height = gy1 - gy0 + 1
        mid = (gy0 + gy1) / 2.0
        centroid = float((ys * rows[ys]).sum() / rows[ys].sum())
        width = x1 - x0 + 1
        if height < 0.35 * h:              # short dash / sustain
            out.append('-')
        elif centroid > mid + 2:
            out.append('D')
        elif centroid < mid - 2:
            out.append('U')
        else:
            out.append('?')
    return ''.join(out)


if __name__ == '__main__':
    video = sys.argv[1]
    t = float(sys.argv[2])
    bbox = [int(a) for a in sys.argv[3:7]]
    print('t=%g bbox=%s -> %s' % (t, bbox, read(video, t, bbox)))
