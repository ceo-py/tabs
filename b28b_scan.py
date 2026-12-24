"""b28b_scan.py - helpers for namespace b28b (Guns N' Roses wave).

  py -3.14 b28b_scan.py rows <ID> <t>       -> row ink profile of bottom strip
  py -3.14 b28b_scan.py strip <ID> t1,t2,.. -> stacked bottom-strip crops
"""
import os
import subprocess
import sys

from PIL import Image

VID = {}


def frame(vid, t, out):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t,
                    '-i', 'dl/%s.mp4' % vid, '-frames:v', '1', out],
                   check=True, capture_output=True)
    return out


def rows(vid, t):
    p = 'frames/b28b_%s/_rows.png' % vid
    frame(vid, t, p)
    im = Image.open(p).convert('L')
    w, h = im.size
    px = im.load()
    print('size', w, h)
    prev = None
    for y in range(h):
        dark = sum(1 for x in range(0, w, 3) if px[x, y] < 120)
        white = sum(1 for x in range(0, w, 3) if px[x, y] > 235)
        n = w // 3
        kind = 'sheet' if white > n * 0.6 else ('dark' if dark > n * 0.6 else 'mix')
        if kind != prev:
            print(y, kind, 'dark=%d white=%d' % (dark, white))
            prev = kind


def strip(vid, ts, y=755, h=325, outw=1500):
    rows_ = []
    for i, t in enumerate(ts):
        p = 'frames/b28b_%s/_s%d.png' % (vid, i)
        frame(vid, t, p)
        im = Image.open(p).convert('RGB').crop((0, y, 1920, y + h))
        im = im.resize((outw, int(h * outw / 1920)), Image.LANCZOS)
        rows_.append(im)
    canvas = Image.new('RGB', (outw, sum(r.size[1] for r in rows_) + 8 * len(rows_)),
                       (30, 30, 30))
    y0 = 0
    for r in rows_:
        canvas.paste(r, (0, y0))
        y0 += r.size[1] + 8
    o = 'frames/b28b_%s/strip.png' % vid
    canvas.save(o)
    print('saved', o, canvas.size, 'ts=', ts)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'rows':
        rows(sys.argv[2], float(sys.argv[3]))
    elif mode == 'strip':
        ts = [float(x) for x in sys.argv[3].split(',')]
        y = int(sys.argv[4]) if len(sys.argv) > 4 else 755
        h = int(sys.argv[5]) if len(sys.argv) > 5 else 325
        strip(sys.argv[2], ts, y, h)
