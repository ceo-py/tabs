"""b23a_ocr.py - local OCR helper for the b23a wave (text-only model needs it).

Usage:
    py -3.14 b23a_ocr.py <image.png> [--crop x,y,w,h] [--min-score 0.4]

Prints recognised lines: "text  @x,y w x h" (score after |).
"""
import os
import sys
import tempfile

sys.stdout.reconfigure(encoding='utf-8')

from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()


def main():
    path = sys.argv[1]
    crop = None
    score_min = 0.35
    scale = 1
    for a in sys.argv[2:]:
        if a.startswith('--crop='):
            x, y, w, h = [int(v) for v in a[7:].split(',')]
            crop = (x, y, w, h)
        elif a.startswith('--min='):
            score_min = float(a[6:])
        elif a.startswith('--scale='):
            scale = float(a[8:])
    if crop or scale != 1:
        from PIL import Image
        im = Image.open(path).convert('RGB')
        if crop:
            im = im.crop((crop[0], crop[1], crop[0] + crop[2], crop[1] + crop[3]))
        if scale != 1:
            im = im.resize((int(im.size[0] * scale), int(im.size[1] * scale)),
                           Image.LANCZOS)
        im.save(os.path.join(tempfile.gettempdir(),
                               'b23a_ocr_%d.png' % os.getpid()))
        path = os.path.join(tempfile.gettempdir(),
                            'b23a_ocr_%d.png' % os.getpid())
    result, _ = ocr(path)
    if not result:
        print('NO TEXT FOUND')
        return
    for box, text, score in result:
        xs = [p[0] for p in box]
        ys = [p[1] for p in box]
        x0, y0 = min(xs), min(ys)
        w = max(xs) - x0
        h = max(ys) - y0
        print('%-60s @%d,%d %dx%d  %s' % (text, x0, y0, w, h, score))


if __name__ == '__main__':
    main()
