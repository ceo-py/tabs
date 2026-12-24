"""b28c_scan.py - helper for namespace b28c (Guns N' Roses wave 28).

Two small checks used while measuring panels:

  blue   <ID> <y> <h> <t1> [t2 ...]   count YouTube-overlay blue pixels in the
                                     sheet strip of each timestamp
  top    <ID> <t>                    print the y where the white sheet starts
"""
import subprocess
import sys
from PIL import Image

TMP = 'frames/b28c_scan_tmp.png'


def grab(vid, t, y, h):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(t), '-i',
                    'dl/%s.mp4' % vid, '-frames:v', '1', '-vf',
                    'crop=1920:%d:0:%d' % (h, y), TMP], check=True, capture_output=True)
    return Image.open(TMP).convert('RGB')


def sheet_top(im):
    px = im.load()
    w, h = im.size
    xs = list(range(0, w, 40))
    for y in range(h):
        if sum(1 for x in xs if sum(px[x, y]) / 3 > 200) > len(xs) * 0.8:
            return y
    return -1


def main():
    mode = sys.argv[1]
    vid = sys.argv[2]
    if mode == 'top':
        t = sys.argv[3]
        im = grab(vid, t, 0, 1080)
        print(vid, t, 'sheet top y =', sheet_top(im))
        return
    y, h = int(sys.argv[3]), int(sys.argv[4])
    for t in sys.argv[5:]:
        im = grab(vid, t, y, h)
        px = im.load()
        w, hh = im.size
        blue = 0
        for yy in range(0, hh, 2):
            for x in range(0, w, 4):
                r, g, b = px[x, yy]
                if b > 110 and b > r + 40 and b > g + 25:
                    blue += 1
        print('%8s  blue=%d' % (t, blue))


if __name__ == '__main__':
    main()
