"""b26c_rows.py - geometry probe: row/column structure of an exact frame.

Usage: py -3.14 b26c_rows.py <vid> [t ...]
Prints, for the first frame given: row bands of "mostly white" (paper),
and the column span of the paper region.
"""
import os
import sys

from PIL import Image

vid = sys.argv[1]
ts = sys.argv[2:] or ['40']
f = 'frames/b26c_%s/e_%s.png' % (vid, ts[0])
im = Image.open(f).convert('L')
W, H = im.size
px = im.load()
print('==', vid, f, im.size)

rows = []
for y in range(H):
    row = [px[x, y] for x in range(0, W, 6)]
    white = sum(1 for v in row if v > 200) / len(row)
    rows.append((y, white))

band = None
for y, w in rows:
    b = 'PAPER' if w > 0.55 else ('mix' if w > 0.2 else 'dark')
    if b != band:
        print('  y=%4d -> %s (white=%.2f)' % (y, b, w))
        band = b

# column span of the paper rows
pr = [y for y, w in rows if w > 0.55]
if pr:
    y0, y1 = min(pr), max(pr)
    cols = []
    for x in range(W):
        vals = [px[x, y] for y in range(y0, y1 + 1, 3)]
        cols.append(sum(1 for v in vals if v > 200) / len(vals))
    cb = None
    for x, c in enumerate(cols):
        b = 'PAPER' if c > 0.55 else ('mix' if c > 0.2 else 'dark')
        if b != cb:
            print('  x=%4d -> %s (white=%.2f)' % (x, b, c))
            cb = b
