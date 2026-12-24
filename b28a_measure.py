"""b28a_measure.py - locate the notation band of a frame (b28a namespace only).

Prints per-row average luminance of a frame so the bright notation sheet can be
found, plus the x-extent of the sheet.

    py -3.14 b28a_measure.py <frame.png> [step]
"""
import sys
from PIL import Image


def main():
    path = sys.argv[1]
    step = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    im = Image.open(path).convert('L')
    w, h = im.size
    px = im.load()
    print('%s %dx%d' % (path, w, h))
    for y in range(0, h, step):
        vals = [px[x, y] for x in range(0, w, 16)]
        avg = sum(vals) / len(vals)
        print('y=%4d avg=%5.1f' % (y, avg))


if __name__ == '__main__':
    main()
