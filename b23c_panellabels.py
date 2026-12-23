"""b23c_panellabels.py - OCR the red bar at the top of each panel crop.

Usage: py -3.14 b23c_panellabels.py <id>
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

TESS = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


def main():
    vid = sys.argv[1]
    spec = json.load(open('b23c_spec/%s.json' % vid, encoding='utf-8'))
    tmp = 'frames/b23c_pl_tmp.png'
    for p in spec['panels']:
        src = Image.open(p['png'])
        im = src.convert('L').crop((0, 0, src.size[0], 64))
        arr = Image.fromarray(255 - np.asarray(im)).resize((im.size[0] * 2, 128), Image.LANCZOS)
        arr.save(tmp)
        txt = subprocess.run([TESS, tmp, 'stdout', '--psm', '7'],
                             capture_output=True, text=True).stdout.strip()
        print('%-28s on-screen bar: "%s"' % (p['label'], txt))


if __name__ == '__main__':
    main()
