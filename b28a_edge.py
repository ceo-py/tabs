"""b28a_edge.py - report dark pixels along the edges of a crop (b28a namespace).

A score that scrolls inside the video frame cuts text at the viewport edge.
A clean panel has no dark pixels in its top rows (text cut in half) and none
in its bottom rows (a half-drawn staff of the next system).

    py -3.14 b28a_edge.py <ID> <y> <h> <t> <t> ...
"""
import os
import subprocess
import sys
from PIL import Image


def frame(vid, t):
    out = 'frames/b28a_%s/f_%s.png' % (vid, t)
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', t, '-i',
                        'dl/%s.mp4' % vid, '-frames:v', '1', out],
                       check=True, capture_output=True)
    return out


def main():
    vid, y, h = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    for t in sys.argv[4:]:
        im = Image.open(frame(vid, t)).convert('L').crop((0, y, 1920, y + h))
        w, hh = im.size
        px = im.load()

        def dark(rows):
            n = 0
            for r in rows:
                for x in range(0, w, 2):
                    if px[x, r] < 140:
                        n += 1
            return n

        top = dark(range(0, 16))
        bot = dark(range(hh - 12, hh))
        print('%s t=%-5s top16=%-6d bottom12=%-6d %s' %
              (vid, t, top, bot,
               'OK' if top < 40 and bot < 40 else 'EDGE-CLIPPED'))


if __name__ == '__main__':
    main()
