"""b28a_band.py - find the notation band of a frame (b28a namespace only).

The white sheet in these lesson videos scrolls, so its top edge moves with the
timestamp.  A sheet row is mostly near-white; a video row never is.  This
extracts one frame with the builder's exact seek and reports the top row of
the white band that runs down to the bottom of the frame.

    py -3.14 b28a_band.py <ID> <t> [t ...]
"""
import os
import subprocess
import sys
from PIL import Image


def sheet_top(path, frac=0.5, white=235):
    im = Image.open(path).convert('L')
    w, h = im.size
    px = im.load()
    bright = []
    for y in range(h):
        n = 0
        tot = 0
        for x in range(0, w, 8):
            tot += 1
            if px[x, y] >= white:
                n += 1
        bright.append(n / tot)
    # walk up from the bottom, tolerate short dark rows inside the sheet
    y = h - 1
    gap = 0
    while y >= 0:
        if bright[y] >= frac:
            gap = 0
        else:
            gap += 1
            if gap > 25:
                break
        y -= 1
    return y + 1 + gap, h


def main():
    vid = sys.argv[1]
    for t in sys.argv[2:]:
        out = 'frames/b28a_%s/f_%s.png' % (vid, t)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', t, '-i',
                        'dl/%s.mp4' % vid, '-frames:v', '1', out],
                       check=True, capture_output=True)
        top, h = sheet_top(out)
        top = top - (top % 2)          # even crop y
        print('%s t=%-4s sheet_top=%4d  bbox=[0, %d, 1920, %d]'
              % (vid, t, top, top, h - top))


if __name__ == '__main__':
    main()
