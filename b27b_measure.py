"""b27b_measure.py - find the horizontal TAB staff lines in a frame.

    py -3.14 b27b_measure.py <frame.png> [x0 x1]

A TAB staff line is a dashed rule: it produces many separate bright runs in one
row, while video content (a white shirt, a guitar) produces few.  So count the
runs, not the raw brightness, and the staff lines fall out cleanly.
"""
import sys
from PIL import Image

path = sys.argv[1]
x0 = int(sys.argv[2]) if len(sys.argv) > 2 else 90
x1 = int(sys.argv[3]) if len(sys.argv) > 3 else 1900
im = Image.open(path).convert('L')
w, h = im.size
px = im.load()
x1 = min(x1, w)
out = []
for y in range(h):
    runs = 0
    inside = False
    for x in range(x0, x1):
        bright = px[x, y] > 110
        if bright and not inside:
            runs += 1
            inside = True
        elif not bright:
            inside = False
    if runs >= 25:
        out.append((y, runs))
print('%s  %dx%d  x[%d:%d]' % (path, w, h, x0, x1))
for y, r in out:
    print('  row %4d  runs=%3d' % (y, r))
