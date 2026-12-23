# -*- coding: utf-8 -*-
"""Apply the measured geometry fixes to the b23 specs and rebuild the cards.

Two kinds of fix:
  * odd bbox y/h (ffmpeg rounds them down, so the panel no longer matches the
    bbox and the card is built from a shifted crop)
  * a strip of black video background / wooden column left at a panel edge

The trim is measured on the rendered panel: an edge row/column is dropped
while it is fully black (or wooden) over the whole panel.  Panels that sit on
a black background on purpose (the overlay layout) are never touched.

    py -3.14 _b23_applytrim.py b23b_spec b23d_spec
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))

# hand measured cases: the bbox has to move, the crop cannot be guessed
OVERRIDES = {}

BUILD = {
    'b22a_spec': 'b22a_build.py',
    'b23a_spec': 'b23a_build.py',
    'b23b_spec': 'b23b_build.py',
    'b23c_spec': 'b23c_build.py',
    'b23d_spec': 'b23d_build.py',
}


def black(a):
    return (a[..., 0] < 60) & (a[..., 1] < 60) & (a[..., 2] < 60)


def wood(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 90) & (r - b > 40) & (r - g > 15) & (g - b > 10)


def trimmable(a):
    return black(a) | wood(a)


def even(v):
    return v - (v % 2)


def even_up(v):
    """round a trim up to an even number of pixels - ffmpeg crops an odd
    x/y down to even, so a 1 px trim would come back"""
    return v + (v % 2)


def measure(path):
    im = Image.open(path).convert('RGB')
    a = np.asarray(im).astype(np.int32)
    white = (a[..., 0] > 200) & (a[..., 1] > 200) & (a[..., 2] > 200)
    if white.mean() < 0.35:
        return None            # overlay panel on a black background
    t = trimmable(a)
    H, W = t.shape
    rows = np.where(t.mean(axis=1) > 0.9)[0]
    cols = np.where(t.mean(axis=0) > 0.9)[0]
    top = 0
    while top < H * 0.25 and top in rows:
        top += 1
    bot = H - 1
    while bot > H * 0.75 and bot in rows:
        bot -= 1
    left = 0
    while left < W * 0.05 and left in cols:
        left += 1
    right = W - 1
    while right > W * 0.95 and right in cols:
        right -= 1
    if (top, bot, left, right) == (0, H - 1, 0, W - 1):
        return None
    return (even_up(top), even_up(H - 1 - bot), even_up(left),
            even_up(W - 1 - right), W, H)


def main():
    dirs = sys.argv[1:] or list(BUILD)
    rebuild = []
    for d in dirs:
        build = BUILD.get(d)
        if not build:
            print('no build script for', d)
            continue
        for f in sorted(os.listdir(os.path.join(ROOT, d))):
            if not f.endswith('.json'):
                continue
            vid = f[:-5]
            path = os.path.join(ROOT, d, f)
            spec = json.load(open(path, encoding='utf-8'))
            changed = False
            for p in spec.get('panels', []):
                name = os.path.splitext(os.path.basename(p['png']))[0]
                ov = OVERRIDES.get((d, vid, name))
                if ov:
                    if p['bbox'] != ov:
                        print('  OVERRIDE %-12s %-14s %s -> %s'
                              % (vid, name, p['bbox'], ov))
                        p['bbox'] = ov
                        changed = True
                    continue
                png = os.path.join(ROOT, p['png'])
                if not os.path.exists(png):
                    continue
                x, y, w, h = p['bbox']
                # ffmpeg rounds an odd y/h down - make the spec say what the
                # crop really is, so the panel and the bbox stay in sync
                if y % 2 or h % 2:
                    ny = y - (y % 2)
                    nh = h - (h % 2)
                    print('  EVEN     %-12s %-14s %s -> [%d, %d, %d, %d]'
                          % (vid, name, p['bbox'], x, ny, w, nh))
                    p['bbox'] = [x, ny, w, nh]
                    changed = True
                    y, h = ny, nh
                m = measure(png)
                if not m:
                    continue
                top, bot, left, right, W, H = m
                x, y, w, h = p['bbox']
                nx = x + left
                nw = w - left - right
                ny = y + top
                nh = h - top - bot
                if nx % 2:
                    nx -= 1
                    nw -= 1
                nw = even(nw)
                ny = even(ny)
                nh = even(nh)
                if nw < 100 or nh < 40:
                    continue
                if [nx, ny, nw, nh] != [x, y, w, h]:
                    print('  TRIM     %-12s %-14s %s -> [%d, %d, %d, %d]'
                          % (vid, name, p['bbox'], nx, ny, nw, nh))
                    p['bbox'] = [nx, ny, nw, nh]
                    changed = True
            if changed:
                with open(path, 'w', encoding='utf-8') as fh:
                    json.dump(spec, fh, ensure_ascii=False, indent=1)
                rebuild.append((build, vid))
    for build, vid in rebuild:
        print('rebuild', build, vid)
        subprocess.run([sys.executable, os.path.join(ROOT, build), vid],
                       cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
