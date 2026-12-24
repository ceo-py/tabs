"""b27b_bleed.py - detect a faint guitar/headstock silhouette over the black TAB strip.

The Dotti Brothers videos sometimes show a dark shape through the black strip.
It is much dimmer than the white staff lines but brighter than the black
background, so count pixels with 18 < luminance < 105 inside the strip.

    py -3.14 b27b_bleed.py <frame.png> [x0 x1 y0 y1]
"""
import sys
from PIL import Image

path = sys.argv[1]
x0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
x1 = int(sys.argv[3]) if len(sys.argv) > 3 else 1920
y0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0
y1 = int(sys.argv[5]) if len(sys.argv) > 5 else 1080
im = Image.open(path).convert('L')
w, h = im.size
px = im.load()
n = 0
worst = []
for y in range(y0, min(y1, h)):
    row = 0
    for x in range(x0, min(x1, w)):
        v = px[x, y]
        if 18 < v < 105:
            row += 1
    if row:
        n += row
        worst.append((row, y))
worst.sort(reverse=True)
print('%s  faint pixels=%d' % (path, n))
for row, y in worst[:8]:
    print('   y=%4d  faint=%d' % (y, row))
