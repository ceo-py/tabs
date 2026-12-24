"""b27a_measure.py - detect the Dotti Brothers TAB strip geometry on a frame.

    py -3.14 b27a_measure.py <frame.png>

Prints the strip top edge, the y of each staff line (rows of long dashed
lines), and the x extent of the notation, so every video can be measured on
its own frame instead of guessing from another video.
"""
import sys

import numpy as np
from PIL import Image


def analyse(path):
    im = Image.open(path).convert('L')
    a = np.asarray(im)
    h, w = a.shape
    # dashed staff lines: look to the right of the tuning column
    body = a[:, 80:w]
    bright = body > 90
    counts = bright.sum(axis=1)
    rows = []
    y = 0
    while y < h:
        if counts[y] > (w - 80) * 0.45:
            s = y
            while y < h and counts[y] > (w - 80) * 0.45:
                y += 1
            rows.append((s, y - 1, int(counts[s:y].max())))
        else:
            y += 1
    print('%s  %dx%d' % (path, w, h))
    print('  dashed rows (y0,y1,maxcount):', rows)
    # horizontal extent of notation: columns with content in the bottom band
    if rows:
        y0 = max(0, rows[0][0] - 12)
        y1 = min(h, rows[-1][1] + 12)
        band = bright[y0:y1]
        colcount = band.sum(axis=0)
        nz = np.nonzero(colcount > 0)[0]
        print('  band y %d..%d  content x %s..%s' % (y0, y1, nz.min() if len(nz) else -1,
                                                    nz.max() if len(nz) else -1))
    # first/last non-black row of the whole frame (to spot a header bar)
    rowany = bright.any(axis=1)
    nzr = np.nonzero(rowany)[0]
    print('  content rows %s..%s' % (nzr.min() if len(nzr) else -1,
                                     nzr.max() if len(nzr) else -1))


if __name__ == '__main__':
    analyse(sys.argv[1])
