"""b26c_edge.py - geometry helpers for exact frames.

Mode strip: py -3.14 b26c_edge.py <frame.png> strip <x0> <x1> <y0> <y1>
    prints the first row where a light band (>=85% pixels > 200) starts and
    stays for 8 rows - i.e. where the scrolling tab strip begins.
"""
import sys

from PIL import Image

im = Image.open(sys.argv[1]).convert('L')
W, H = im.size
px = im.load()
mode = sys.argv[2]

if mode == 'strip':
    x0, x1, y0, y1 = [int(v) for v in sys.argv[3:7]]
    found = -1
    for y in range(y0, min(y1, H) - 8):
        ok = True
        for k in range(8):
            vals = [px[x, y + k] for x in range(x0, min(x1, W), 4)]
            if sum(1 for v in vals if v > 200) / len(vals) < 0.85:
                ok = False
                break
        if ok:
            found = y
            break
    print('strip top = %d' % found)
