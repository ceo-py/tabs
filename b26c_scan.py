"""b26c_scan.py - stack one crop region from many timestamps into one sheet.

Usage: py -3.14 b26c_scan.py <vid> <out.png> <x,y,w,h> <t1,t2,...> [scale]
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

vid, out, region, times = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
scale = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
x, y, w, h = [int(v) for v in region.split(',')]
ts = [float(v) for v in times.split(',')]

tmp = 'frames/b26c_%s/scan' % vid
os.makedirs(tmp, exist_ok=True)
tiles = []
for t in ts:
    p = '%s/%s.png' % (tmp, str(t).replace('.', '_'))
    if not os.path.exists(p):
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(t), '-i',
                        'dl/%s.mp4' % vid, '-frames:v', '1',
                        '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), p], check=True)
    im = Image.open(p).convert('RGB')
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)))
    tiles.append((t, im))

lab = 34
fnt = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 24)
W = max(im.width for _, im in tiles) + 120
H = sum(im.height + lab for _, im in tiles)
sheet = Image.new('RGB', (W, H), (16, 16, 16))
d = ImageDraw.Draw(sheet)
cy = 0
for t, im in tiles:
    d.text((6, cy + 6), 't=%g' % t, font=fnt, fill=(255, 220, 0))
    sheet.paste(im, (120, cy))
    cy += im.height + lab
sheet.save(out)
print('saved', out, sheet.size)
