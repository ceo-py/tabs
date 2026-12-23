"""b23c_timeline.py - sample the red section bar every N seconds and OCR it,
giving the true label timeline of the video (the survey grouping can merge
different labels whose glyphs are similar).

Usage: py -3.14 b23c_timeline.py <id> [step]
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b23c_ocr import grab

TESS = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


def dur(video):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                        'format=duration', '-of', 'csv=p=0', video],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def bar_label(video, t, rb):
    tmp = 'frames/b23c_tl_tmp.png'
    grab(video, t, tmp)
    x0, y0, w, h = rb
    im = Image.open(tmp).convert('L').crop((x0, y0, x0 + w, y0 + h))
    im = Image.fromarray(255 - np.asarray(im)).resize((w * 2, h * 2), Image.LANCZOS)
    p = tmp + '.ocr.png'
    im.save(p)
    txt = subprocess.run([TESS, p, 'stdout', '--psm', '7'],
                         capture_output=True, text=True,
                         encoding='utf-8', errors='replace').stdout.strip()
    os.remove(p)
    return txt


def main():
    vid = sys.argv[1]
    step = float(sys.argv[2]) if len(sys.argv) > 2 else 8.0
    video = 'dl/w4_%s.mp4' % vid
    rb = None
    if len(sys.argv) > 3:
        rb = [int(v) for v in sys.argv[3].split(',')]
    sj = 'frames/b23c_%s/sections.json' % vid
    if rb is None and os.path.exists(sj):
        import json
        secs = json.load(open(sj))['sections']
        for s in secs:
            if s['rb']:
                rb = s['rb']
                break
    if not rb:
        rb = [248, 560, 1672, 64]
    total = dur(video)
    timeline = []
    t = 0.0
    while t <= total:
        lbl = bar_label(video, t, rb)
        if timeline and timeline[-1][1] == lbl:
            timeline[-1][2] = t
        else:
            timeline.append([t, lbl, t])
        t += step
    for t0, lbl, t1 in timeline:
        print('t=%g-%g  "%s"' % (t0, t1, lbl))


if __name__ == '__main__':
    main()
