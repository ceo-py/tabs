"""b23d_scan.py - private scan helper (namespace b23d).

For every section found by b23d_survey.py, extract the frame at the section's
representative time, OCR the red label bar (rotated upright when vertical) and
OCR the panel crop, printing the text found.  This lets the agent read section
titles, chord names and strumming rows straight off the frames.

Usage: py -3.14 b23d_scan.py <video> <id> [section_indices...]
"""
import json
import subprocess
import sys

from PIL import Image
from rapidocr_onnxruntime import RapidOCR

_engine = None


def get_engine():
    global _engine
    if _engine is None:
        _engine = RapidOCR()
    return _engine


def ocr(im):
    import numpy as np
    if isinstance(im, Image.Image):
        im = np.asarray(im.convert('RGB'))
    result, _ = get_engine()(im)
    out = []
    if result:
        for box, text, score in result:
            xs = [p[0] for p in box]
            ys = [p[1] for p in box]
            out.append((min(xs), min(ys), max(xs), max(ys), text, float(score)))
    return out


def grab(video, t, bbox, out):
    x, y, w, h = bbox
    cmd = ['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
           '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), out]
    subprocess.run(cmd, check=True, capture_output=True)
    return Image.open(out).convert('RGB')


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    video = sys.argv[1]
    vid = sys.argv[2]
    want = [int(a) for a in sys.argv[3:]]
    base = 'frames/b23d_%s' % vid
    secs = json.load(open(base + '/sections.json'))['sections']
    if want:
        secs = [secs[i] for i in want]
    for i, s in enumerate(secs):
        t = s['rep']
        rb = s['rb']
        box = s['box']
        print('=== section #%d  t=%g-%g  rep=%g  box=%s' % (i, s['t0'], s['t1'], t, box))
        if rb:
            bar = grab(video, t, rb, base + '/_scan_bar.png')
            if bar.size[1] > bar.size[0]:
                bar = bar.rotate(-90, expand=True)
            for x0, y0, x1, y1, text, score in ocr(bar):
                print('  LABEL %.2f  %s' % (score, text))
        panel = grab(video, t, box, base + '/scan_%02d.png' % i)
        for x0, y0, x1, y1, text, score in ocr(panel):
            print('  PANEL %.2f  [%d,%d]  %s' % (score, x0, y0, text))


if __name__ == '__main__':
    main()
