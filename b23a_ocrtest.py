"""b23a_ocrtest.py - experiment: preprocess the chord row several ways, OCR each.

Usage: py -3.14 b23a_ocrtest.py <png> --crop x,y,w,h
Tries: raw, otsu-binarized, inverted; each at 3x and 5x. Prints OCR results.
"""
import os
import sys
import tempfile

import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

sys.stdout.reconfigure(encoding='utf-8')
ocr = RapidOCR()


def otsu(a):
    hist, _ = np.histogram(a, bins=256, range=(0, 256))
    total = a.size
    sum_all = np.arange(256) * hist
    sum_b = 0.0
    w_b = 0
    best_t, best_var = 0, -1
    for t in range(256):
        w_b += hist[t]
        if w_b == 0:
            continue
        w_f = total - w_b
        if w_f == 0:
            break
        sum_b += t * hist[t]
        m_b = sum_b / w_b
        m_f = (sum_all.sum() - sum_b) / w_f
        var = w_b * w_f * (m_b - m_f) ** 2
        if var > best_var:
            best_var, best_t = var, t
    return best_t


def run(img, tag):
    tmp = os.path.join(tempfile.gettempdir(), 'b23a_t.png')
    img.save(tmp)
    result, _ = ocr(tmp)
    parts = []
    if result:
        for box, text, score in result:
            xs = [p[0] for p in box]
            parts.append('%r@%d(%.2f)' % (text, min(xs), float(score)))
    print('  [%s] %s' % (tag, '  '.join(parts) if parts else 'NO TEXT'))


def main():
    path = sys.argv[1]
    crop = None
    for a in sys.argv[2:]:
        if a.startswith('--crop='):
            crop = [int(v) for v in a[7:].split(',')]
    im = Image.open(path).convert('L')
    if crop:
        im = im.crop((crop[0], crop[1], crop[0] + crop[2], crop[1] + crop[3]))
    a = np.asarray(im)
    t = otsu(a)
    print('otsu threshold =', t)
    for scale in (3, 5):
        big = im.resize((im.size[0] * scale, im.size[1] * scale), Image.LANCZOS)
        run(big, 'raw x%d' % scale)
        ba = np.asarray(big)
        run(Image.fromarray(np.where(ba < t, 0, 255).astype(np.uint8)), 'otsu x%d' % scale)
        run(Image.fromarray(np.where(ba >= t, 0, 255).astype(np.uint8)), 'inv x%d' % scale)


if __name__ == '__main__':
    main()
