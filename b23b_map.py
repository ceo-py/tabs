"""b23b_map.py - ASCII map of a video region (the agent has no image input,
so regions are 'seen' as character maps).

  py -3.14 b23b_map.py <video> <t> <x> <y> <w> <h> [rowpx] [colpx]

Symbols:  R = reddish block, # = very dark (<60), + = mid (60-128),
          . = light/white, space = blank.
"""
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image


def main():
    video = sys.argv[1]
    t = float(sys.argv[2])
    x, y, w, h = [int(a) for a in sys.argv[3:7]]
    rh = int(sys.argv[7]) if len(sys.argv) > 7 else 6
    cw = int(sys.argv[8]) if len(sys.argv) > 8 else 14
    tmp = tempfile.mktemp(suffix='.png')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), tmp],
                    check=True, capture_output=True)
    a = np.asarray(Image.open(tmp).convert('RGB')).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    gray = a.mean(axis=2)
    print('map of crop=%d:%d:%d:%d at t=%g  (rows step %d, cols step %d)' % (w, h, x, y, t, rh, cw))
    for ry in range(0, h, rh):
        line = []
        for cx in range(0, w, cw):
            rs, gs, bs = r[ry:ry + rh, cx:cx + cw], g[ry:ry + rh, cx:cx + cw], b[ry:ry + rh, cx:cx + cw]
            reddish = (rs > gs) & (rs > bs)
            if reddish.mean() > 0.4:
                line.append('R')
            elif gray[ry:ry + rh, cx:cx + cw].mean() < 60:
                line.append('#')
            elif gray[ry:ry + rh, cx:cx + cw].mean() < 128:
                line.append('+')
            else:
                line.append('.')
        print('%4d %s' % (ry, ''.join(line)))


if __name__ == '__main__':
    main()