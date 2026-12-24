"""b27a_crop.py - crop a region of a source video with an optional pixel zoom.

    py -3.14 b27a_crop.py <ID> <t> <x> <y> <w> <h> [zoom] [out.png]

Used for reading notation: the crop must come from the SAME -ss seek the
builder uses, so the panel and the reading agree.
"""
import os
import subprocess
import sys


def main():
    vid = sys.argv[1]
    t = sys.argv[2]
    x, y, w, h = (int(v) for v in sys.argv[3:7])
    zoom = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    out = sys.argv[8] if len(sys.argv) > 8 else 'frames/b27a_%s/_crop.png' % vid
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    vf = 'crop=%d:%d:%d:%d' % (w, h, x, y)
    if zoom != 1:
        vf += ',scale=iw*%d:ih*%d' % (zoom, zoom)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', t, '-i', 'dl/%s.mp4' % vid,
                    '-frames:v', '1', '-vf', vf, out], check=True, capture_output=True)
    print(out)


if __name__ == '__main__':
    main()
