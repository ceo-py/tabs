"""b27b_strips.py - stack the TAB-strip crops of one video at several timestamps.

    py -3.14 b27b_strips.py <ID> <y0> <h> <t1> <t2> ...

Writes frames/b27b_<ID>/sheet_<n>.png so several candidate panels can be judged
in one look.  Crop box is the measured staff band of that video.
"""
import os
import subprocess
import sys

from PIL import Image

vid = sys.argv[1]
y0, h = int(sys.argv[2]), int(sys.argv[3])
times = sys.argv[4:]
base = 'frames/b27b_%s' % vid
os.makedirs(base, exist_ok=True)
w = {'qX-loEBDCCU': 1280}.get(vid, 1920)

imgs = []
for t in times:
    p = '%s/strip_%s.png' % (base, t)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', t, '-i', 'dl/%s.mp4' % vid,
                    '-frames:v', '1', '-vf', 'crop=%d:%d:0:%d' % (w, h, y0), p],
                   check=True, capture_output=True)
    imgs.append((t, Image.open(p)))

H = sum(i.size[1] + 26 for _, i in imgs)
sheet = Image.new('RGB', (w, H), (20, 20, 20))
from PIL import ImageDraw, ImageFont
d = ImageDraw.Draw(sheet)
f = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 18)
y = 0
for t, im in imgs:
    d.text((6, y + 4), 't=%s' % t, font=f, fill=(255, 210, 0))
    sheet.paste(im, (0, y + 26))
    y += im.size[1] + 26
out = '%s/sheet.png' % base
sheet.save(out)
print(out, sheet.size)
