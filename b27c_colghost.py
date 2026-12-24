"""b27c_colghost.py - per column ghost profile of the TAB strip.

    py -3.14 b27c_colghost.py <ID> <crop_y> <crop_h> <t> ...

Prints, per 100 px column, the fraction of pixels that are dim (15..90) -
the instrument ghosting through the translucent strip.  Staff dashes and note
numbers are brighter than 90 and are not counted.
"""
import subprocess
import sys

from PIL import Image
import numpy as np


def main():
    vid, y, h = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    for t in sys.argv[4:]:
        p = 'frames/b27c_%s/colg.png' % vid
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(t),
                        '-i', 'dl/%s.mp4' % vid, '-frames:v', '1',
                        '-vf', 'crop=1920:%d:0:%d' % (h, y), p],
                       check=True, capture_output=True)
        lum = np.asarray(Image.open(p).convert('RGB')).max(axis=2)
        ghost = (lum >= 15) & (lum <= 90)
        out = []
        for c in range(19):
            seg = ghost[:, c * 100:(c + 1) * 100]
            out.append('%4d:%4.1f' % (c * 100, 100 * seg.mean()))
        print('t=%-4s %s' % (t, ' '.join(out)))


if __name__ == '__main__':
    main()
