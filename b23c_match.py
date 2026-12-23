"""b23c_match.py - template-match a glyph region against candidate strings.

Crops the dark-pixel bounding box of a region of a video frame, then renders
each candidate string in Arial (bold/regular) at the same height and scores
pixel overlap (IoU).  Prints the best candidate.

Usage: py -3.14 b23c_match.py <video> <t> <x0> <y0> <x1> <y1> "cand1" "cand2" ...
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'
F_REG = r'C:\Windows\Fonts\arial.ttf'
GRID_H, GRID_W = 72, 512


def render(cand, gh, fp):
    """Render cand in font fp so its ink height == gh; return bool mask."""
    f = ImageFont.truetype(fp, gh * 2)
    bbox = f.getbbox(cand)
    w, h = bbox[2] - bbox[0], max(1, bbox[3] - bbox[1])
    scale = gh / h
    rw = max(1, int(round(w * scale))) + 4
    im = Image.new('L', (rw, gh + 4), 255)
    d = ImageDraw.Draw(im)
    d.text((0, -bbox[1] * scale), cand, font=f, fill=0)
    return np.asarray(im) < 140


def main():
    video, t = sys.argv[1], float(sys.argv[2])
    x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
    cands = sys.argv[7:]
    tmp = 'frames/b23c_match_tmp.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', tmp], check=True)
    a = np.asarray(Image.open(tmp).convert('L'))[y0:y1 + 1, x0:x1 + 1]
    dark = a < 140
    if dark.sum() == 0:
        print('no dark pixels')
        return
    ys, xs = np.nonzero(dark)
    glyph = dark[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    gh, gw = glyph.shape
    print('glyph bbox %dx%d at (%d,%d)' % (gw, gh, x0 + int(xs.min()), y0 + int(ys.min())))
    g = np.asarray(Image.fromarray((glyph * 255).astype(np.uint8))
                   .resize((GRID_W, GRID_H), Image.LANCZOS)) > 100
    results = []
    for cand in cands:
        best = 0.0
        for fp in (F_BOLD, F_REG):
            r = render(cand, gh, fp)
            # crop rendered to its ink bbox, then grid-compare
            if r.sum() == 0:
                continue
            rys, rxs = np.nonzero(r)
            r = r[rys.min():rys.max() + 1, rxs.min():rxs.max() + 1]
            rr = np.asarray(Image.fromarray((r * 255).astype(np.uint8))
                            .resize((GRID_W, GRID_H), Image.LANCZOS)) > 100
            inter = (g & rr).sum()
            union = (g | rr).sum()
            best = max(best, inter / union if union else 0)
        results.append((best, cand))
    for s, c in sorted(results, reverse=True):
        print('  %-16s IoU=%.3f' % (c, s))
    print('BEST: "%s" (IoU=%.3f)' % (results[0][1], results[0][0]))


if __name__ == '__main__':
    main()
