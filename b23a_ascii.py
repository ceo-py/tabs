"""b23a_ascii.py - render an image region as ASCII art (text-only vision aid).

Usage: py -3.14 b23a_ascii.py <png> [--crop x,y,w,h] [--cols N] [--thresh T]
Downsamples the region to N columns and prints a '#'/'.' map. Dark pixels -> '#'.
"""
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')


def main():
    path = sys.argv[1]
    crop = None
    cols = 200
    thresh = 140
    for a in sys.argv[2:]:
        if a.startswith('--crop='):
            crop = [int(v) for v in a[7:].split(',')]
        elif a.startswith('--cols='):
            cols = int(a[7:])
        elif a.startswith('--thresh='):
            thresh = int(a[9:])
    im = Image.open(path).convert('L')
    if crop:
        im = im.crop((crop[0], crop[1], crop[0] + crop[2], crop[1] + crop[3]))
    W, H = im.size
    rows = max(1, int(cols * H / W / 2))  # char aspect ~2:1
    im = im.resize((cols, rows), Image.LANCZOS)
    a = np.asarray(im)
    lines = []
    for r in a:
        lines.append(''.join('#' if v < thresh else ('+' if v < 200 else '.')
                             for v in r))
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
