# -*- coding: utf-8 -*-
"""Independent check of the b27 wave geometry (orchestrator scratch).

Measures the TAB strip of a video without touching any agent namespace:
frames go to frames/_b27chk_<ID>/, nothing in b27a_..b27d_ is read or written.

    py -3.14 _b27chk.py rows <vid> <t1,t2,...>
    py -3.14 _b27chk.py strip <vid> <t1,t2,...>
"""
import os
import subprocess
import sys

from PIL import Image

R = os.path.dirname(os.path.abspath(__file__))


def exact(vid, t):
    dst = os.path.join(R, 'frames', '_b27chk_%s' % vid, 'f%s.png' % str(t).replace('.', '_'))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i',
                    os.path.join(R, 'dl', '%s.mp4' % vid), '-frames:v', '1', dst],
                   check=True, cwd=R)
    return dst


def lit_rows(path):
    """rows that carry the white TAB sheet, from the bottom up"""
    im = Image.open(path).convert('RGB')
    w, h = im.size
    px = im.load()
    out = []
    for y in range(h - 1, 0, -1):
        lit = sum(1 for x in range(0, w, 4) if sum(px[x, y]) > 300)
        if lit > w // 8:
            out.append(y)
    return out


def strip(vid, ts):
    """the band of lit rows, top and bottom edge, per timestamp"""
    for t in ts:
        rows = lit_rows(exact(vid, float(t)))
        if not rows:
            print('t=%-6s no lit band' % t)
            continue
        top, bottom = min(rows), max(rows)
        print('t=%-6s lit band  y=%d..%d  (h=%d)' % (t, top, bottom, bottom - top + 1))


def main():
    mode, vid = sys.argv[1], sys.argv[2]
    ts = sys.argv[3].split(',')
    if mode == 'rows':
        for t in ts:
            rows = lit_rows(exact(vid, float(t)))
            print('t=%-6s %s' % (t, rows[:40]))
    elif mode == 'strip':
        strip(vid, ts)


if __name__ == '__main__':
    main()
