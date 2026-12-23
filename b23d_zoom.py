"""b23d_zoom.py - private zoom-OCR helper (namespace b23d).

Extract a region of a video frame, upscale it, and OCR it - used to read the
chord row and the strumming row of a TAB sheet precisely.

Usage: py -3.14 b23d_zoom.py <video> <t> <x> <y> <w> <h> <scale> [out.png]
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
    video, t = sys.argv[1], float(sys.argv[2])
    x, y, w, h, scale = (int(a) for a in sys.argv[3:8])
    out = sys.argv[8] if len(sys.argv) > 8 else 'frames/b23d_zoom.png'
    cmd = ['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
           '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), out]
    subprocess.run(cmd, check=True, capture_output=True)
    im = Image.open(out).convert('RGB')
    big = im.resize((im.size[0] * scale, im.size[1] * scale), Image.LANCZOS)
    result, _ = get_engine()(np.asarray(big))
    if result:
        for box, text, score in result:
            xs = [p[0] for p in box]
            ys = [p[1] for p in box]
            print('%.2f  [%d,%d]  %s' % (float(score), min(xs), min(ys), text))
    else:
        print('(no text)')


if __name__ == '__main__':
    main()
