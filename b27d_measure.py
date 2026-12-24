"""b27d_measure.py - locate the horizontal staff lines of a TAB overlay band.

    py -3.14 b27d_measure.py <ID> <t> [x0] [x1]

Prints, for the given second, the brightest rows in the given x window so the
staff lines of the overlay band can be read off exactly.
"""
import subprocess
import sys

from PIL import Image


def main():
    vid, t = sys.argv[1], float(sys.argv[2])
    x0 = int(sys.argv[3]) if len(sys.argv) > 3 else 1600
    x1 = int(sys.argv[4]) if len(sys.argv) > 4 else 1900
    png = 'frames/b27d_%s/m_%s.png' % (vid, str(t).replace('.', '_'))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t,
                    '-i', 'dl/%s.mp4' % vid, '-frames:v', '1', png],
                   check=True, capture_output=True)
    im = Image.open(png).convert('L')
    px = im.load()
    w, h = im.size
    rows = []
    for y in range(700, h):
        vals = [px[x, y] for x in range(x0, x1, 2)]
        rows.append((y, sum(vals) / len(vals)))
    # the overlay band starts where the row brightness collapses
    start = next(y for y, v in rows if v < 90)
    print('overlay top ~', start)
    band = [(y, v) for y, v in rows if y >= start]
    peaks = sorted(band, key=lambda r: -r[1])[:40]
    seen = []
    for y, v in peaks:
        if all(abs(y - s) > 3 for s in seen):
            seen.append(y)
    print('bright rows:', sorted(seen))


if __name__ == '__main__':
    main()
