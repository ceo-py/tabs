"""b23d_rows.py - private sheet-row reader (namespace b23d).

Detects the text rows of a TAB sheet (via dark-pixel row density), then OCRs
the chord-name zone at the top of each row plus the bottom strumming row.
Prints one line per detected band so the agent can read the chord progressions
and the strumming pattern straight off the frame.

Usage: py -3.14 b23d_rows.py <video> <t> <x> <y> <w> <h>
"""
import subprocess
import sys

import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

_engine = None


def get_engine():
    global _engine
    if _engine is None:
        _engine = RapidOCR()
    return _engine


def bands_of(rows, thr, gap=8):
    out = []
    start = None
    last = None
    for i, v in enumerate(rows):
        if v > thr:
            if start is None:
                start = i
            last = i
        else:
            if start is not None and i - last > gap:
                out.append((start, last))
                start = None
    if start is not None:
        out.append((start, last))
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    video, t = sys.argv[1], float(sys.argv[2])
    x, y, w, h = (int(a) for a in sys.argv[3:7])
    out = 'frames/b23d_rowtmp.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), out],
                   check=True, capture_output=True)
    im = Image.open(out).convert('RGB')
    a = np.asarray(im).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dark = (r < 110) & (g < 110) & (b < 110)
    rowc = dark.sum(axis=1)
    bs = bands_of(rowc, 30)
    for (y0, y1) in bs:
        # chord-name zone: top of the band
        cy0 = max(0, y0 - 8)
        cy1 = min(im.size[1], y0 + 62)
        crop = im.crop((0, cy0, im.size[0], cy1))
        big = crop.resize((crop.size[0] * 2, crop.size[1] * 2), Image.LANCZOS)
        res, _ = get_engine()(np.asarray(big))
        texts = ' '.join(t_[1] for t_ in (res or []))
        print('band abs_y=%d..%d (h=%d)  ->  %s' % (y + y0, y + y1, y1 - y0 + 1, texts))
    # bottom strumming row: lowest band
    if bs:
        y0, y1 = bs[-1]
        cy0 = max(0, y0 - 8)
        cy1 = min(im.size[1], y1 + 12)
        crop = im.crop((0, cy0, im.size[0], cy1))
        big = crop.resize((crop.size[0] * 3, crop.size[1] * 3), Image.LANCZOS)
        res, _ = get_engine()(np.asarray(big))
        texts = ' '.join(t_[1] for t_ in (res or []))
        print('STRUM abs_y=%d..%d  ->  %s' % (y + y0, y + y1, texts))


if __name__ == '__main__':
    main()
