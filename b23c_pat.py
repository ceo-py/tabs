"""b23c_pat.py - read the strumming-pattern glyph row out of a frame.

Finds the row band that holds the pattern letters (below the red
"STRUMMING PATTERN" title), drops the thin vertical separator bars, groups
the remaining columns into glyphs and reports each glyph as D/U (OCR of the
single character) plus whether it is printed black (accent) or grey.

Usage: py -3.14 b23c_pat.py <video> <t> <x0> <x1> <y0> <y1>
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

TESS = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


def frame(video, t, tmp):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', tmp], check=True)
    return np.asarray(Image.open(tmp).convert('RGB')).astype(np.int16)


def groups(cols, gap=1):
    out, start = [], None
    for i, v in enumerate(cols):
        if v and start is None:
            start = i
        elif not v and start is not None:
            out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, len(cols) - 1))
    return out


def main():
    video, t = sys.argv[1], float(sys.argv[2])
    x0, x1, y0, y1 = (int(a) for a in sys.argv[3:7])
    dark = len(sys.argv) > 7 and sys.argv[7] == 'dark'
    tmp = 'frames/b23c_pat_tmp.png'
    a = frame(video, t, tmp)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(axis=2)
    mn = a.min(axis=2)
    grey = (mx - mn) < 22                 # not red / not coloured
    # light sheet: ink is darker than the paper; dark sheet: ink is lighter
    ink = grey & (mx > 140) if dark else grey & (mx < 246)
    region = ink[y0:y1, x0:x1]
    h, w = region.shape
    colcnt = region.sum(axis=0)
    tall = colcnt > 0.75 * h              # vertical separator bars
    keep = ~tall
    rowcnt = (region[:, keep]).sum(axis=1)
    bands = []
    start = None
    for i, v in enumerate(rowcnt):
        if v > 2 and start is None:
            start = i
        elif v <= 2 and start is not None:
            if i - start >= 8:
                bands.append((start, i - 1))
            start = None
    if start is not None and h - start >= 8:
        bands.append((start, h - 1))
    print('bands (abs y):', [(y0 + s, y0 + e, e - s + 1) for s, e in bands])
    if not bands:
        print('no bands')
        return
    im = Image.open(tmp).convert('RGB')
    # the red "STRUMMING PATTERN" title anchors the pattern row below it
    redrow = ((r > 120) & (g < 95) & (b < 95))[:, x0:x1].sum(axis=1)
    rys = [i for i, v in enumerate(redrow) if v > 3]
    redbottom = max(rys) if rys else y0
    best = None
    for s, e in bands:
        band = region[s:e + 1]
        colcnt2 = (band[:, keep]).sum(axis=0)
        gl = groups(colcnt2 > 0)
        wide = [g for g in gl if g[1] - g[0] >= 24]
        print('band y=%d-%d h=%d  groups=%d  wide=%d' %
              (y0 + s, y0 + e, e - s + 1, len(gl), len(wide)))
        if y0 + s > redbottom and len(wide) >= 3 and best is None:
            best = (s, e, gl)
    if best is None:
        print('no glyph band')
        return
    s, e, gl = best
    out = []
    for gi, (c0, c1) in enumerate(gl):
        gx0, gx1 = x0 + c0, x0 + c1
        sub = a[y0 + s:y0 + e + 1, gx0:gx1 + 1]
        dark = int(sub.min())
        out.append((gx0, gx1, dark))
    print('glyphs: %d (band y=%d-%d)' % (len(out), y0 + s, y0 + e))
    for gi, (gx0, gx1, dark) in enumerate(out):
        patch = im.crop((gx0, y0 + s, gx1 + 1, y0 + e + 1)).convert('L')
        p = tmp + '.ocr.png'
        patch.resize((patch.size[0] * 4, patch.size[1] * 4), Image.LANCZOS).save(p)
        txt = subprocess.run([TESS, p, 'stdout', '--psm', '10', '-c',
                              'tessedit_char_whitelist=DU'],
                             capture_output=True, text=True,
                             encoding='utf-8', errors='replace').stdout.strip()
        os.remove(p)
        print('  %2d x=%4d-%4d ocr=%-3s min=%3d %s' %
              (gi, gx0, gx1, txt, dark, 'BLACK(accent)' if dark < 100 else 'grey'))


if __name__ == '__main__':
    main()
