"""b27a_bleed.py - find timestamps where the TAB strip is free of video bleed.

    py -3.14 b27a_bleed.py <ID> <band_top> <band_bottom> <t1> <t2> ...

The Dotti Brothers TAB strip is drawn over the video with transparency, so the
guitar can show through the black band.  The tab itself is bright white
(>90) or pure black; anything mid-grey inside the band is video bleed.
Prints the mid-grey fraction of the band for each timestamp (lower = cleaner).
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image


def grey_fraction(video, t, y0, y1, x0=300, x1=1500):
    out = 'frames/_bleed_%s_%s.png' % (os.path.basename(video), t)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', t, '-i', video,
                    '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (x1 - x0, y1 - y0, x0, y0),
                    out], check=True, capture_output=True)
    a = np.asarray(Image.open(out).convert('L'))
    os.remove(out)
    mid = ((a > 12) & (a < 88)).mean()
    return mid


def main():
    vid = sys.argv[1]
    y0, y1 = int(sys.argv[2]), int(sys.argv[3])
    for t in sys.argv[4:]:
        f = grey_fraction('dl/%s.mp4' % vid, t, y0, y1)
        print('%6s  bleed=%.4f  %s' % (t, f, 'CLEAN' if f < 0.01 else ''))


if __name__ == '__main__':
    main()
