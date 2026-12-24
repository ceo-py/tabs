"""b27b_shot.py - extract an exact frame (same -ss the builder uses) and measure it.

    py -3.14 b27b_shot.py <ID> <t> [x0 x1]

Writes frames/b27b_<ID>/exact_<t>.png and prints the dashed staff lines.
"""
import os
import subprocess
import sys
from PIL import Image

vid, t = sys.argv[1], sys.argv[2]
x0 = int(sys.argv[3]) if len(sys.argv) > 3 else 90
x1 = int(sys.argv[4]) if len(sys.argv) > 4 else 1900
base = 'frames/b27b_%s' % vid
os.makedirs(base, exist_ok=True)
out = '%s/exact_%s.png' % (base, t)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', t, '-i', 'dl/%s.mp4' % vid,
                '-frames:v', '1', out], check=True, capture_output=True)

im = Image.open(out).convert('L')
w, h = im.size
px = im.load()
x1 = min(x1, w)
lines = []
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
        lines.append((y, runs))
print('%s t=%s  %dx%d' % (vid, t, w, h))
for y, r in lines:
    print('  row %4d  runs=%3d' % (y, r))
