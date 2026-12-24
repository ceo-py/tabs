"""b27c_scan.py - find the exact seconds where the TAB strip is on screen.

The Dotti Brothers videos show the tab overlay only in bursts, so the probe
grid index does not tell us when it is up.  This extracts 1 fps crops of the
bottom band and reports the rows that look like the dashed staff lines.

    py -3.14 b27c_scan.py <ID> [band_top]
"""
import os
import subprocess
import sys

from PIL import Image
import numpy as np


def main():
    vid = sys.argv[1]
    top = int(sys.argv[2]) if len(sys.argv) > 2 else 820
    tmp = 'frames/b27c_%s/scan' % vid
    os.makedirs(tmp, exist_ok=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    # crop the bottom band and halve it - the dashed staff lines keep their
    # ink fraction, the text becomes small but the lines stay countable
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'dl/%s.mp4' % vid,
                    '-vf', 'fps=1,crop=1920:%d:0:%d,scale=960:%d'
                             % (1080 - top, top, (1080 - top) // 2),
                    os.path.join(tmp, 's_%04d.png')], check=True, capture_output=True)
    for i, f in enumerate(sorted(os.listdir(tmp))):
        a = np.asarray(Image.open(os.path.join(tmp, f)).convert('RGB')).max(axis=2)
        ink = a > 45
        frac = ink.mean(axis=1)
        lines = [y for y in range(ink.shape[0]) if frac[y] > 0.40]
        # group into bands
        bands = []
        for y in lines:
            if bands and y - bands[-1][-1] <= 2:
                bands[-1].append(y)
            else:
                bands.append([y])
        top_px = [b[0] * 2 + top for b in bands]
        print('t=%3d  nlines=%2d  staff_top=%s' % (i, len(bands), top_px))


if __name__ == '__main__':
    main()
