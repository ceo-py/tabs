"""b23a_scan.py - stack one fixed region of the video over time into a montage.

Used for the two non-standard GZ2H layouts (chord overlay / vertical red
section bar), where b23a_survey.py finds no sections.

Usage:
    py -3.14 b23a_scan.py <video> <id> <name> <interval> <x0,y0,w,h>

Writes frames/b23a_<id>/scan_<name>.png: one row per sampled second, each row
= the cropped region with a "t=..." caption on the left.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'
TILE_W = 900


def main():
    video, vid, name = sys.argv[1], sys.argv[2], sys.argv[3]
    interval = float(sys.argv[4])
    x0, y0, w, h = [int(v) for v in sys.argv[5].split(',')]
    base = 'frames/b23a_%s' % vid
    tmpd = os.path.join(base, 'scan_%s_p' % name)
    os.makedirs(tmpd, exist_ok=True)
    for f in os.listdir(tmpd):
        os.remove(os.path.join(tmpd, f))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', video, '-vf',
                    'fps=1/%.4f' % interval, os.path.join(tmpd, 'p_%04d.png')],
                   check=True, capture_output=True)
    files = sorted(os.path.join(tmpd, f) for f in os.listdir(tmpd)
                   if f.endswith('.png'))
    rows = []
    for i, f in enumerate(files):
        im = Image.open(f).convert('RGB').crop((x0, y0, x0 + w, y0 + h))
        if im.size[0] > TILE_W:
            im = im.resize((TILE_W, max(1, int(im.size[1] * TILE_W / im.size[0]))))
        rows.append((round(i * interval, 2), im))
    cap_w = 70
    W = cap_w + TILE_W + 8
    H = sum(t.size[1] + 6 for _, t in rows)
    canvas = Image.new('RGB', (W, H), (18, 18, 18))
    d = ImageDraw.Draw(canvas)
    fnt = ImageFont.truetype(F_BOLD, 20)
    y = 0
    for t, im in rows:
        d.rectangle([0, y, cap_w, y + im.size[1]], fill=(0, 0, 0))
        d.text((4, y + 4), '%g' % t, font=fnt, fill=(255, 210, 0))
        canvas.paste(im, (cap_w, y))
        y += im.size[1] + 6
    out = os.path.join(base, 'scan_%s.png' % name)
    canvas.save(out)
    print('saved', out, canvas.size, 'rows', len(rows))


if __name__ == '__main__':
    main()
