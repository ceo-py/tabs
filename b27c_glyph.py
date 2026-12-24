"""b27c_glyph.py - x positions of the note glyphs in a TAB strip row band.

    py -3.14 b27c_glyph.py <ID> <crop_y> <crop_h> <t>

Prints the bright column clusters (note numbers) inside the strip, so a crop
width can be chosen that does not slice a digit in half.
"""
import subprocess
import sys

from PIL import Image
import numpy as np


def main():
    vid, y, h, t = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
    p = 'frames/b27c_%s/glyph.png' % vid
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t,
                    '-i', 'dl/%s.mp4' % vid, '-frames:v', '1',
                    '-vf', 'crop=1920:%d:0:%d' % (h, y), p], check=True, capture_output=True)
    lum = np.asarray(Image.open(p).convert('RGB')).max(axis=2)
    # the staff dashes are thin rows; the digits are the tall glyphs
    ink = lum > 120
    h = ink.shape[0]
    tall = np.zeros(1920, dtype=bool)
    for x in range(1920):
        run = 0
        for y in range(h):
            if ink[y, x]:
                run += 1
                if run >= 8:        # a digit glyph is much taller than a dash
                    tall[x] = True
                    break
            else:
                run = 0
    groups = []
    run = None
    for x in range(1920):
        if tall[x]:
            if run is None:
                run = [x, x]
            else:
                run[1] = x
        elif run is not None:
            groups.append(tuple(run))
            run = None
    if run:
        groups.append(tuple(run))
    print('%s t=%.1f  glyph column groups:' % (vid, t))
    print('  ' + ' '.join('%d-%d' % g for g in groups))


if __name__ == '__main__':
    main()
