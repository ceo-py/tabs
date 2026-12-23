"""b23c_snap.py - crop a region of a video frame at a timestamp.

Usage: py -3.14 b23c_snap.py <video> <t> <x> <y> <w> <h> <out.png> [scale]
x/y/w/h default to the whole frame when omitted.
"""
import os
import subprocess
import sys


def main():
    video = sys.argv[1]
    t = float(sys.argv[2])
    args = [int(a) for a in sys.argv[3:7]]
    out = sys.argv[7]
    scale = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0
    x, y, w, h = args
    vf = 'crop=%d:%d:%d:%d' % (w, h, x, y)
    if scale != 1.0:
        vf += ',scale=iw*%.4f:ih*%.4f' % (scale, scale)
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', '-vf', vf, out], check=True)
    print('saved', out)


if __name__ == '__main__':
    main()
