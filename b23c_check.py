"""b23c_check.py - programmatic card verification (no vision input available).

Usage: py -3.14 b23c_check.py <id>
Checks every panel PNG in the spec (red bar on top, white sheet, no dark rows,
clean edges) and OCRs the finished card's footer + note regions.
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

TESS = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


def ocr(im, psm=7, invert=False):
    a = np.asarray(im.convert('L'))
    if invert:
        a = 255 - a
    tmp = 'frames/b23c_check_tmp.png'
    Image.fromarray(a).save(tmp)
    r = subprocess.run([TESS, tmp, 'stdout', '--psm', str(psm)],
                       capture_output=True, text=True)
    return r.stdout.strip()


def check_panel(path):
    im = Image.open(path).convert('RGB')
    a = np.asarray(im).astype(np.int32)
    h, w = a.shape[:2]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red = (r > 120) & (g < 95) & (b < 95)
    white = (r > 200) & (g > 200) & (b > 200)
    dark = (r < 60) & (g < 60) & (b < 60)
    problems = []
    # top band must be the red section bar, not a dark leak
    top = red[:min(64, h)].mean()
    if top < 0.3:
        problems.append('top band not red (red frac %.2f)' % top)
    # no fully-dark rows anywhere (clipped edge / junk)
    for y in range(h):
        if dark[y].mean() > 0.9:
            problems.append('dark row at y=%d' % y)
            break
    # left/right edge columns should not be dark
    if dark[:, 0].mean() > 0.5 or dark[:, -1].mean() > 0.5:
        problems.append('dark edge column')
    # sheet area mostly white
    wf = white[int(h * 0.15):].mean()
    if wf < 0.35:
        problems.append('sheet white frac low (%.2f)' % wf)
    return problems, (top, wf)


def main():
    vid = sys.argv[1]
    spec = json.load(open('b23c_spec/%s.json' % vid, encoding='utf-8'))
    ok = True
    for p in spec['panels']:
        probs, (top, wf) = check_panel(p['png'])
        status = 'OK' if not probs else 'PROBLEM'
        print('panel %-24s %s  top_red=%.2f white=%.2f %s' %
              (os.path.basename(p['png']), status, top, wf, '; '.join(probs)))
        if probs:
            ok = False
    # card checks: footer + note OCR
    card = Image.open(spec['out']).convert('RGB')
    W, H = card.size
    foot = card.crop((0, H - 130, W, H))
    txt = ocr(foot, 7)
    print('card footer OCR: "%s"' % txt[:120])
    if 'GuitarZero2HeroExpress' not in txt:
        print('  WARNING: footer channel name not detected')
    note = card.crop((0, H - 260, W, H - 40))
    ntxt = ocr(note, 6, invert=True)
    print('card note OCR: "%s"' % ntxt[:200])
    print('OVERALL:', 'OK' if ok else 'PROBLEMS FOUND')


if __name__ == '__main__':
    main()
