"""b27b_clean.py - rank seconds by how much guitar silhouette bleeds through the strip.

A dark silhouette over the black TAB strip sits at 12 < luminance < 70; the
staff lines and digits are white and the strip background is near black.

    py -3.14 b27b_clean.py <ID> <y0> <h> <w> <t1> <t2> ...
"""
import subprocess
import sys

from PIL import Image

vid = sys.argv[1]
y0, h, w = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
times = [float(t) for t in sys.argv[5:]]
path = 'frames/b27b_%s/_probe.png' % vid
for t in times:
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.2f' % t, '-i',
                    'dl/%s.mp4' % vid, '-frames:v', '1', '-vf',
                    'crop=%d:%d:0:%d' % (w, h, y0), path],
                   check=True, capture_output=True)
    im = Image.open(path).convert('L')
    px = im.load()
    ww, hh = im.size
    n = 0
    for y in range(0, hh, 2):
        for x in range(0, ww, 2):
            v = px[x, y]
            if 12 < v < 70:
                n += 1
    print('  t=%-7.1f bleed=%d' % (t, n))
