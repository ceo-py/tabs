"""b23b_ocr.py - OCR helper for the b23b namespace.

The card agent's model has no image input, so frames are "read" with
rapidocr-onnxruntime instead of the image tool.  Two modes:

  py -3.14 b23b_ocr.py <video> <id> --secs
      reads frames/b23b_<id>/sections.json, crops every section at its
      representative time and OCRs the red label bar and the panel box.

  py -3.14 b23b_ocr.py <video> <t> <x> <y> <w> <h> [<t2> ...]
      crops one bbox at one (or several) timestamps and OCRs it.

  py -3.14 b23b_ocr.py <png>
      OCRs a finished card PNG (verification of title/subtitle/note).
"""
import json
import os
import subprocess
import sys
import tempfile

from rapidocr_onnxruntime import RapidOCR

engine = RapidOCR()


def crop(video, t, bbox, tmp):
    x, y, w, h = bbox
    cmd = ['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
           '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), tmp]
    r = subprocess.run(cmd, capture_output=True)
    return os.path.exists(tmp) and r.returncode == 0


def ocr(img):
    result, _ = engine(img)
    if not result:
        return []
    return [(t, box, s) for box, t, s in result]


def fmt(lines):
    return ' | '.join('%s(%.2f)' % (t, float(s)) for t, _b, s in lines)


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    args = sys.argv[1:]
    if args[-1] == '--secs':
        video, vid = args[0], args[1]
        base = 'frames/b23b_%s' % vid
        secs = json.load(open(base + '/sections.json', encoding='utf-8'))
        tmp = tempfile.mktemp(suffix='.png')
        for i, s in enumerate(secs['sections']):
            rb, box, rep = s['rb'], s['box'], s['rep']
            print('#%d t=%g ranges=%s box=%s' % (i, rep, s['ranges'], box))
            if rb:
                if crop(video, rep, rb, tmp):
                    print('   LABEL: ' + fmt(ocr(tmp)))
            if crop(video, rep, box, tmp):
                print('   PANEL: ' + fmt(ocr(tmp)))
        return

    if args[0].lower().endswith('.png'):
        for t, _b, s in ocr(args[0]):
            print('%s  (%.2f)' % (t, float(s)))
        return

    video = args[0]
    times = [float(a) for a in args[1:2]]
    bbox = [int(a) for a in args[2:6]]
    tmp = tempfile.mktemp(suffix='.png')
    for t in times:
        if not crop(video, t, bbox, tmp):
            print('t=%g crop FAILED' % t)
            continue
        print('t=%g box=%s' % (t, bbox))
        for txt, _b, s in ocr(tmp):
            print('   %s  (%.2f)' % (txt, float(s)))


if __name__ == '__main__':
    main()
