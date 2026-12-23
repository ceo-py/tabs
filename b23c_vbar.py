"""b23c_vbar.py - read the section title from a VERTICAL red bar.

The bar (white lettering rotated 90 deg on red) is cropped, rotated upright,
reduced to its glyph bounding box and OCRed at every sample time.

Usage: py -3.14 b23c_vbar.py <video> <x> <y> <w> <h> <step>
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

TESS = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


def dur(video):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                        'format=duration', '-of', 'csv=p=0', video],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def read(video, t, x, y, w, h):
    tmp = 'frames/b23c_vbar_tmp.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', tmp], check=True)
    im = Image.open(tmp).convert('RGB').crop((x, y, x + w, y + h)).rotate(-90, expand=True)
    a = np.asarray(im).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red = (r > 110) & (g < 100) & (b < 100)
    ys, xs = np.nonzero(red)
    if len(xs) < 10:
        return ''
    rb = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    sub = im.crop(rb)
    sa = np.asarray(sub).astype(np.int16)
    r, g, b = sa[..., 0], sa[..., 1], sa[..., 2]
    white = (r > 185) & (g > 185) & (b > 185)
    ys, xs = np.nonzero(white)
    if len(xs) < 10:
        return ''
    gl = sub.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    gl = gl.convert('L')
    gl = Image.fromarray(255 - np.asarray(gl)).resize((gl.size[0] * 3, gl.size[1] * 3),
                                                      Image.LANCZOS)
    p = tmp + '.ocr.png'
    gl.save(p)
    txt = subprocess.run([TESS, p, 'stdout', '--psm', '7'], capture_output=True,
                         text=True, encoding='utf-8', errors='replace').stdout.strip()
    os.remove(p)
    return txt


def main():
    video = sys.argv[1]
    x, y, w, h = (int(a) for a in sys.argv[2:6])
    step = float(sys.argv[6])
    t = 0.0
    while t <= dur(video):
        print('t=%-6g "%s"' % (t, read(video, t, x, y, w, h)))
        t += step


if __name__ == '__main__':
    main()
