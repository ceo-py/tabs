"""b26a_measure.py - scratch geometry helper for namespace b26a.

modes:
  py -3.14 b26a_measure.py rows <vid> <t1,t2,...>      lit-row report per frame
  py -3.14 b26a_measure.py sheet <vid> <t1,t2,...>      white-sheet bbox per frame
  py -3.14 b26a_measure.py lbl <vid> <t1,t2,...>       vertical section label + ts
"""
import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'


def exact(vid, t, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i',
                    'dl/%s.mp4' % vid, '-frames:v', '1', dst], check=True)
    return dst


def frame(vid, t):
    dst = 'frames/b26a_%s/ex/f%s.png' % (vid, str(t).replace('.', '_'))
    return exact(vid, float(t), dst)


def lit_rows(path):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    px = im.load()
    out = []
    for y in range(h - 1, 0, -2):
        lit = sum(1 for x in range(0, w, 4) if sum(px[x, y]) > 300)
        if lit > 60:
            out.append((y, lit))
    return out


def white_box(path, thresh=600, frac=0.5):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    px = im.load()
    rows = [sum(1 for x in range(0, w, 8) if sum(px[x, y]) > thresh) for y in range(h)]
    thr = (w // 8) * frac
    ys = [y for y, v in enumerate(rows) if v > thr]
    if not ys:
        return None
    y0, y1 = min(ys), max(ys)
    cols = [sum(1 for y in range(y0, y1, 4) if sum(px[x, y]) > thresh) for x in range(w)]
    ct = max(1, ((y1 - y0) // 4) * frac)
    xs = [x for x, v in enumerate(cols) if v > ct]
    return (min(xs), max(xs), y0, y1)


def labels(vid, ts, x0=1700, x1=1920, y0=140, y1=660, out=None):
    tiles = []
    for t in ts:
        im = Image.open(frame(vid, t)).convert('RGB').crop((x0, y0, x1, y1))
        im = im.rotate(-90, expand=True)
        canvas = Image.new('RGB', (im.width, im.height + 30), (0, 0, 0))
        canvas.paste(im, (0, 30))
        ImageDraw.Draw(canvas).text((6, 6), 't=%ss' % t, font=ImageFont.truetype(F_BOLD, 22),
                                    fill=(255, 220, 0))
        tiles.append(canvas)
    W = max(t.width for t in tiles)
    H = sum(t.height for t in tiles)
    c = Image.new('RGB', (W, H), (0, 0, 0))
    y = 0
    for t in tiles:
        c.paste(t, (0, y))
        y += t.height
    out = out or 'frames/b26a_%s/ex/labels.png' % vid
    c.save(out)
    print(out, c.size)


if __name__ == '__main__':
    mode, vid = sys.argv[1], sys.argv[2]
    ts = [v for v in sys.argv[3].split(',')]
    if mode == 'rows':
        for t in ts:
            print('t=%s' % t, lit_rows(frame(vid, t))[:26])
    elif mode == 'sheet':
        for t in ts:
            print('t=%s' % t, white_box(frame(vid, t)))
    elif mode == 'lbl':
        labels(vid, ts)
