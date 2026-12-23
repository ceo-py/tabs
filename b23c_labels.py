"""b23c_labels.py - OCR the red section-title bar of every surveyed section.

Usage: py -3.14 b23c_labels.py <id>          (reads frames/b23c_<id>/sections.json)
Prints: #idx  t=rep  rb=[...]  label=<OCR text>
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b23c_ocr import grab, ocr

TESS = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


def bar_label(video, t, rb):
    x0, y0, w, h = rb
    tmp = 'frames/b23c_label_tmp.png'
    grab(video, t, tmp)
    from PIL import Image
    im = Image.open(tmp).convert('L').crop((x0, y0, x0 + w, y0 + h))
    # white lettering on red -> invert so glyphs are dark on light
    im = Image.fromarray(255 - __import__('numpy').asarray(im)).resize(
        (im.size[0] * 2, im.size[1] * 2), Image.LANCZOS)
    p = tmp + '.ocr.png'
    im.save(p)
    txt = subprocess.run([TESS, p, 'stdout', '--psm', '7'],
                         capture_output=True, text=True).stdout.strip()
    os.remove(p)
    return txt


def main():
    vid = sys.argv[1]
    secs = json.load(open('frames/b23c_%s/sections.json' % vid))
    video = 'dl/w4_%s.mp4' % vid
    for i, s in enumerate(secs['sections']):
        rb = s['rb']
        if not rb:
            print('#%d t=%s rb=None' % (i, s['rep']))
            continue
        print('#%d t=%s rb=%s  label="%s"' % (i, s['rep'], rb,
              bar_label(video, s['rep'], rb)))


if __name__ == '__main__':
    main()
