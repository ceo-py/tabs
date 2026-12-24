"""b27c_ghost.py - per second count of dim video pixels showing through the strip.

Staff dashes and note numbers are bright (>150).  The instrument ghosting
through the translucent strip is dim (15..90).  Counting those pixels gives a
"how dirty is this second's tab" score.

    py -3.14 b27c_ghost.py <ID> <crop_y> <crop_h>
"""
import os
import subprocess
import sys

from PIL import Image
import numpy as np


def main():
    vid, y, h = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    tmp = 'frames/b27c_%s/ghost' % vid
    os.makedirs(tmp, exist_ok=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'dl/%s.mp4' % vid,
                    '-vf', 'fps=1,crop=1920:%d:0:%d' % (h, y),
                    os.path.join(tmp, 'g_%04d.png')], check=True, capture_output=True)
    out = []
    for i, f in enumerate(sorted(os.listdir(tmp))):
        lum = np.asarray(Image.open(os.path.join(tmp, f)).convert('RGB')).max(axis=2)
        g = ((lum >= 15) & (lum <= 90)).mean()
        out.append((g, i))
    out.sort()
    print('%s  least ghosty seconds:' % vid)
    for g, i in out[:18]:
        print('   t=%3d  ghost=%.4f' % (i, g))


if __name__ == '__main__':
    main()
