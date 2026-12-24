"""b28d_rows.py - print mean brightness per source row of one frame.

Used to find the exact y where the notation sheet starts (the sheet rows are
much brighter than the video picture above it).

    py -3.14 b28d_rows.py <ID> <t>
"""
import subprocess
import sys

from PIL import Image

vid, t = sys.argv[1], float(sys.argv[2])
png = 'frames/b28d_%s/_rows.png' % vid
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(t), '-i',
                'dl/%s.mp4' % vid, '-frames:v', '1', png], check=True,
               capture_output=True)
im = Image.open(png).convert('L')
w, h = im.size
px = im.load()
prev = None
for y in range(0, h, 2):
    row = [px[x, y] for x in range(0, w, 16)]
    m = sum(row) / len(row)
    if prev is not None and abs(m - prev) > 40:
        print('jump at y=%d  %.1f -> %.1f' % (y, prev, m))
    prev = m
