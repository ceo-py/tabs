"""b25d_edge.py - pick a crop width that ends in a blank column, so a panel
never cuts a TAB character in half.

    py -3.14 b25d_edge.py <video> <t> <x> <y> <w> <h> <max_extra>
prints the recommended width (<= w+max_extra) whose last 5 columns are blank.
"""
import subprocess
import sys

import numpy as np
from PIL import Image


def main():
    video, t, x, y, w, h = (sys.argv[1], sys.argv[2]) + tuple(int(v) for v in sys.argv[3:7])
    extra = int(sys.argv[7]) if len(sys.argv) > 7 else 120
    f = 'frames/b25d_tmp.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(t), '-i', video,
                    '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w + extra, h, x, y), f],
                   check=True, capture_output=True)
    a = np.array(Image.open(f).convert('L'))
    ink = (a > 200).sum(axis=0)
    best = None
    for W in range(w, w + extra):
        if ink[W - 6:W].sum() == 0 and (best is None or W > best):
            best = W
    print('%s t=%s  requested=%d  clean_width=%s' % (video, t, w, best))


if __name__ == '__main__':
    main()
