"""b23d_ocr.py - OCR helper (private, namespace b23d).

Reads a PNG with RapidOCR and prints every recognized text line with its
bounding box, so the agent can read section labels, chord names and
strumming rows straight off the frames without a vision model.

Usage:
  py -3.14 b23d_ocr.py <png> [<png> ...]
"""
import sys

from rapidocr_onnxruntime import RapidOCR

_engine = None


def get_engine():
    global _engine
    if _engine is None:
        _engine = RapidOCR()
    return _engine


def ocr(path):
    result, _ = get_engine()(path)
    out = []
    if result:
        for box, text, score in result:
            xs = [p[0] for p in box]
            ys = [p[1] for p in box]
            out.append((min(xs), min(ys), max(xs), max(ys), text, float(score)))
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    for path in sys.argv[1:]:
        print('=== %s' % path)
        for x0, y0, x1, y1, text, score in ocr(path):
            print('  [%4d,%4d,%4d,%4d] %.2f  %s' % (x0, y0, x1, y1, score, text))


if __name__ == '__main__':
    main()
