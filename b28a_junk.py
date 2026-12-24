"""b28a_junk.py - find the blue "LessTone.com" subscription badge in a frame.

The badge is a saturated blue circle that pops up over the notation sheet.
It must not end up inside a card panel.

    py -3.14 b28a_junk.py <ID> <t> [t ...]
"""
import os
import subprocess
import sys
from PIL import Image


def blue_box(path):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    px = im.load()
    xs, ys, n = [], [], 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if b > 120 and b > r + 45 and b > g + 25:
                n += 1
                xs.append(x)
                ys.append(y)
    if n < 400:
        return None
    return (min(xs), min(ys), max(xs), max(ys), n)


def main():
    vid = sys.argv[1]
    for t in sys.argv[2:]:
        out = 'frames/b28a_%s/j_%s.png' % (vid, t)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', t, '-i',
                        'dl/%s.mp4' % vid, '-frames:v', '1', out],
                       check=True, capture_output=True)
        b = blue_box(out)
        print('%s t=%-5s %s' % (vid, t, 'CLEAN' if b is None else
                                'BLUE badge x%d..%d y%d..%d n=%d' % b))


if __name__ == '__main__':
    main()
