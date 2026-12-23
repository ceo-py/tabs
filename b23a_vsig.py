"""b23a_vsig.py - group frames by a section-title region and montage one row
per section.  For the two non-standard GZ2H layouts (vertical red bar, red
title text on the dark background) that b23a_survey.py does not detect.

Usage:
    py -3.14 b23a_vsig.py <video> <id> <name> <interval> <x0,y0,w,h> <white|red>

Writes frames/b23a_<id>/vsig_<name>.png: one row per section run, caption
"t=a-b" + the cropped region at the run's representative time.
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'
TILE_W = 900


def bands(flags, min_run=1):
    out, start = [], None
    for i, v in enumerate(flags):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= min_run:
                out.append((start, i - 1))
            start = None
    if start is not None and len(flags) - start >= min_run:
        out.append((start, len(flags) - 1))
    return out


def mask_of(im, mode):
    a = np.asarray(im.convert('RGB')).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    if mode == 'white':
        return (r > 185) & (g > 185) & (b > 185)
    return (r > 110) & (g < 100) & (b < 100)


def sig(im, mode):
    m = mask_of(im, mode)
    if m.sum() < 10:
        return None
    cols = bands(m.sum(axis=0) > 0, 1)
    rows = bands(m.sum(axis=1) > 0, 1)
    if not cols or not rows:
        return None
    m = m[rows[0][0]:rows[-1][1] + 1, cols[0][0]:cols[-1][1] + 1]
    return m.tobytes()


def main():
    video, vid, name = sys.argv[1], sys.argv[2], sys.argv[3]
    interval = float(sys.argv[4])
    x0, y0, w, h = [int(v) for v in sys.argv[5].split(',')]
    mode = sys.argv[6]
    base = 'frames/b23a_%s' % vid
    tmpd = os.path.join(base, 'vsig_%s_p' % name)
    os.makedirs(tmpd, exist_ok=True)
    for f in os.listdir(tmpd):
        os.remove(os.path.join(tmpd, f))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', video, '-vf',
                    'fps=1/%.4f' % interval, os.path.join(tmpd, 'p_%04d.png')],
                   check=True, capture_output=True)
    files = sorted(os.path.join(tmpd, f) for f in os.listdir(tmpd)
                   if f.endswith('.png'))
    runs = []
    for i, f in enumerate(files):
        t = round(i * interval, 2)
        im = Image.open(f).convert('RGB')
        s = sig(im.crop((x0, y0, x0 + w, y0 + h)), mode)
        if s is None:
            continue
        if runs and runs[-1][0] == s:
            runs[-1][2] = t
        else:
            runs.append([s, t, t])
    rows = []
    for s, t0, t1 in runs:
        crop = Image.open(files[int(round(t0 / interval))]).convert('RGB')
        crop = crop.crop((x0, y0, x0 + w, y0 + h))
        if crop.size[0] > TILE_W:
            crop = crop.resize((TILE_W, max(1, int(crop.size[1] * TILE_W / crop.size[0]))))
        rows.append((t0, t1, crop))
    cap_w = 150
    W = cap_w + TILE_W + 8
    H = sum(t.size[1] + 6 for _, _, t in rows)
    canvas = Image.new('RGB', (W, H), (18, 18, 18))
    d = ImageDraw.Draw(canvas)
    fnt = ImageFont.truetype(F_BOLD, 20)
    y = 0
    for t0, t1, im in rows:
        d.rectangle([0, y, cap_w, y + im.size[1]], fill=(0, 0, 0))
        d.text((4, y + 4), 't=%g-%g' % (t0, t1), font=fnt, fill=(255, 210, 0))
        canvas.paste(im, (cap_w, y))
        y += im.size[1] + 6
    out = os.path.join(base, 'vsig_%s.png' % name)
    canvas.save(out)
    print('saved', out, canvas.size, 'runs', len(rows))
    for t0, t1, _ in rows:
        print('   t=%g-%g' % (t0, t1))


if __name__ == '__main__':
    main()
