"""b23d_sheetread.py - full-sheet OCR reader (namespace b23d).

Extracts the TAB sheet region at a given time, upscales it, and OCRs every
token so chord names and the strumming pattern can be read straight off the
frame. Coordinates are printed so ambiguous chords can be zoomed.

Usage: py -3.14 b23d_sheetread.py <video> <t> <scale> [x y w h]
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


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    video, t, scale = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    if len(sys.argv) >= 8:
        x, y, w, h = (int(a) for a in sys.argv[4:8])
    else:
        x, y, w, h = 244, 560, 1676, 516
    out = 'frames/b23d_sheet_%d.png' % int(t)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), out],
                   check=True, capture_output=True)
    im = Image.open(out).convert('RGB')
    big = im.resize((im.size[0] * scale, im.size[1] * scale), Image.LANCZOS)
    res, _ = get_engine()(np.asarray(big))
    if not res:
        print('(no text)')
        return
    for box, text, score in res:
        xs = [p[0] for p in box]
        ys = [p[1] for p in box]
        print('%.2f  x=%4d y=%4d  %s' % (float(score), min(xs), min(ys), text))


if __name__ == '__main__':
    main()
