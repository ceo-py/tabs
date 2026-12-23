"""b25b_lane.py - stack the text lane of a video's TAB sheet into one tall
image so the whole timeline can be scanned for chord names / section titles.

    py -3.14 b25b_lane.py <ID> <y0> <y1> [step] [out]
"""
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'


def main():
    vid, y0, y1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    out = sys.argv[5] if len(sys.argv) > 5 else 'frames/b25b_%s/lane.png' % vid
    files = sorted(glob.glob('frames/b25b_%s/p/p_*.png' % vid))[::step]
    rows = []
    fnt = ImageFont.truetype(F_BOLD, 22)
    for i, f in enumerate(files):
        src = Image.open(f).convert('RGB')
        top = y0
        if top < 0:  # auto: start at the first mostly-white row of the sheet
            a = np.asarray(src.convert('L'))
            white = (a > 235).mean(axis=1)
            top = next((y for y in range(a.shape[0]) if white[y] > 0.5), 0)
        im = src.crop((0, top, 1920, y1))
        lab = Image.new('RGB', (70, im.size[1]), (20, 20, 20))
        ImageDraw.Draw(lab).text((4, 4), 't=%d' % (i * 5 * step), font=fnt, fill=(255, 220, 0))
        rows.append((lab, im))
    W = 70 + 1920
    H = sum(a.size[1] for _, a in rows)
    canvas = Image.new('RGB', (W, H), (20, 20, 20))
    y = 0
    for a, b in rows:
        canvas.paste(a, (0, y))
        canvas.paste(b, (70, y))
        y += b.size[1]
    canvas.save(out)
    print('saved', out, canvas.size, 'frames', len(rows))


if __name__ == '__main__':
    main()
