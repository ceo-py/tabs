"""b23c_chords.py - find and read the chord-name rows inside a tab sheet.

Scans the sheet region below the red bar, OCRs each text band, and keeps the
tokens that look like chord names (A-G root, optional b/#, m/maj/min/dim/sus/
add/alt, digits, slashes, parentheses).  Lyrics words are filtered out by the
regex.

Usage: py -3.14 b23c_chords.py <video> <t> <sheet_y0> <sheet_y1> [x0] [x1]
"""
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

TESS = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

CHORD_RE = re.compile(
    r'^[A-G][#b]?(m|M|maj|min|dim|sus|add|alt|aug)?[0-9]{0,2}'
    r'(\([0-9x#]+\))?([/-][A-G][#b]?.*)?$')


def bands(dark, min_h=4, max_h=40):
    rows = dark.sum(axis=1)
    out, start = [], None
    for i, v in enumerate(rows):
        if v > 3 and start is None:
            start = i
        elif v <= 3 and start is not None:
            if max_h >= i - start >= min_h:
                out.append((start, i - 1))
            start = None
    if start is not None and max_h >= len(rows) - start >= min_h:
        out.append((start, len(rows) - 1))
    return out


def main():
    video, t = sys.argv[1], float(sys.argv[2])
    y0, y1 = int(sys.argv[3]), int(sys.argv[4])
    x0 = int(sys.argv[5]) if len(sys.argv) > 5 else 250
    x1 = int(sys.argv[6]) if len(sys.argv) > 6 else 1920
    tmp = 'frames/b23c_chords_tmp.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', tmp], check=True)
    a = np.asarray(Image.open(tmp).convert('L'))[y0:y1 + 1, x0:x1]
    dark = a < 120
    for by0, by1 in bands(dark):
        strip = dark[by0:by1 + 1]
        # crop a slightly padded band and OCR it
        im = Image.open(tmp).convert('RGB').crop(
            (x0, y0 + by0 - 2, x1, y0 + by1 + 3))
        im = im.resize((im.size[0] * 3, im.size[1] * 3), Image.LANCZOS)
        p = tmp + '.ocr.png'
        im.save(p)
        txt = subprocess.run([TESS, p, 'stdout', '--psm', '7'],
                             capture_output=True, text=True).stdout.strip()
        os.remove(p)
        toks = [w for w in txt.replace('|', ' ').split() if w]
        chords = [w for w in toks if CHORD_RE.match(w.strip('—-_=~'))]
        kind = 'CHORDS' if len(chords) >= 2 else ('lyrics?' if toks else 'empty')
        print('band y=%d-%d  %s' % (y0 + by0, y0 + by1, kind))
        if chords:
            print('   chords: ' + ' '.join(chords))
            if len(chords) != len(toks):
                print('   raw:    ' + ' '.join(toks[:14]))
        elif toks:
            print('   text:   ' + ' '.join(toks[:12]))


if __name__ == '__main__':
    main()
