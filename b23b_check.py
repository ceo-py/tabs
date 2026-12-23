"""b23b_check.py - pixel-level verification of panel crops (the agent model
has no image input, so panels are verified with pixel statistics + OCR).

  py -3.14 b23b_check.py <png> [<png> ...]

For each panel PNG reports: size, fraction of white (sheet) / red (bar) /
dark pixels, and the top / bottom row and left / right column stats - a
clipped sheet, a dark row leaking from an odd crop y, or a wood-column
sliver shows up here.
"""
import os
import sys

import numpy as np
from PIL import Image


def report(path):
    im = np.asarray(Image.open(path).convert('RGB')).astype(np.int16)
    h, w, _ = im.shape
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    white = (r > 205) & (g > 205) & (b > 205)
    red = (r > 120) & (g < 95) & (b < 95)
    dark = (r < 60) & (g < 60) & (b < 60)
    print('%s  %dx%d  white=%.2f red=%.2f dark=%.2f' %
          (os.path.basename(path), w, h, white.mean(), red.mean(), dark.mean()))
    print('   top row: white=%.2f dark=%.2f   bottom row: white=%.2f dark=%.2f' %
          (white[0].mean(), dark[0].mean(), white[-1].mean(), dark[-1].mean()))
    print('   left col: white=%.2f dark=%.2f   right col: white=%.2f dark=%.2f' %
          (white[:, 0].mean(), dark[:, 0].mean(), white[:, -1].mean(), dark[:, -1].mean()))


if __name__ == '__main__':
    for p in sys.argv[1:]:
        report(p)
