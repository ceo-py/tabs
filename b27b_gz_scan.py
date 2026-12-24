"""b27b_gz_scan.py - find the seconds where a notation overlay is on screen.

Extracts small thumbnails at 2 fps and reports the frames whose picture is much
brighter than the usual black performance shot - that is where a white notation
sheet / Guitar-Pro score is flashed on screen.

    py -3.14 b27b_gz_scan.py <ID>
"""
import os
import subprocess
import sys

from PIL import Image

vid = sys.argv[1]
root = os.path.abspath('frames/b27b_%s/scan' % vid)
os.makedirs(root, exist_ok=True)
for f in os.listdir(root):
    os.remove(os.path.join(root, f))

subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'dl/%s.mp4' % vid,
                '-vf', 'fps=2,scale=480:270', os.path.join(root, 't_%05d.png')],
               check=True, capture_output=True)

files = sorted(os.listdir(root))
rows = []
for i, f in enumerate(files):
    im = Image.open(os.path.join(root, f)).convert('L')
    px = im.load()
    bright = sum(1 for y in range(0, 270, 3) for x in range(0, 480, 3) if px[x, y] > 140)
    rows.append((i * 0.5, bright))
rows.sort(key=lambda r: -r[1])
print('top bright frames (t, bright-samples of 160x90):')
for t, b in rows[:40]:
    print('  t=%7.1f  %d' % (t, b))
print('\nall frames with bright >= 200:')
prev = -99
for t, b in rows:
    if b >= 200 and t - prev > 0.4:
        print('  t=%7.1f  %d' % (t, b))
        prev = t
