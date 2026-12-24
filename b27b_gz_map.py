"""b27b_gz_map.py - map the GuitarZero2Hero notation overlay.

Uses the 2 fps thumbnails already written by b27b_gz_scan.py to find the
intervals where the white TAB sheet is on screen, and tiles the vertical
section label (the red band on the right) so the section names can be read.

    py -3.14 b27b_gz_map.py <ID>
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

vid = sys.argv[1]
root = 'frames/b27b_%s/scan' % vid
files = sorted(os.listdir(root))

# thumbnail = 480x270 (scale of 1920x1080 by 4).  TAB sheet region in the
# thumbnail: x 130..450, y 34..144
hits = []
for i, f in enumerate(files):
    im = Image.open(os.path.join(root, f)).convert('L')
    px = im.load()
    tot = 0
    n = 0
    for y in range(34, 145, 2):
        for x in range(130, 450, 2):
            tot += px[x, y]
            n += 1
    hits.append((i * 0.5, tot / n))

runs = []
start = None
for t, v in hits:
    if v > 150:
        if start is None:
            start = t
    else:
        if start is not None:
            runs.append((start, t - 0.5))
            start = None
if start is not None:
    runs.append((start, hits[-1][0]))
print('TAB sheet on screen:')
for a, b in runs:
    if b - a >= 1.0:
        print('   %7.1f .. %7.1f   (%.1fs)' % (a, b, b - a))

# tile the right-hand vertical label band, rotated so the word reads sideways
FONT = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 22)
picks = []
for a, b in runs:
    if b - a >= 4:
        picks.append((a + (b - a) / 2, a))
picks.append((runs[0][0] + 1, runs[0][0]))
picks = sorted(set(picks))
tiles = []
for mid, _ in picks:
    p = 'frames/b27b_%s/lab_%s.png' % (vid, mid)
    os.system('ffmpeg -y -v error -ss %.2f -i dl/%s.mp4 -frames:v 1 -vf '
              '"crop=120:440:1800:140" %s' % (mid, vid, p))
    im = Image.open(p).convert('RGB').rotate(-90, expand=True)
    tiles.append((mid, im))

W, H = tiles[0][1].size
cols = 3
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (W + 8), rows * (H + 30)), (20, 20, 20))
d = ImageDraw.Draw(sheet)
for i, (mid, im) in enumerate(tiles):
    x = (i % cols) * (W + 8)
    y = (i // cols) * (H + 30)
    d.text((x + 4, y + 4), 't=%.1f' % mid, font=FONT, fill=(255, 220, 0))
    sheet.paste(im, (x, y + 28))
out = 'frames/b27b_%s/labels.png' % vid
sheet.save(out)
print(out, sheet.size, len(tiles))
