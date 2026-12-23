"""b23c_ocr.py - OCR helper for the b23c wave (vision input unavailable to this
agent, so section labels / chord text are read via Tesseract off real frames).

Usage:
  py -3.14 b23c_ocr.py <video> <t> <x> <y> <w> <h> [psm] [--invert]
Prints the OCR text of the cropped region.
"""
import os
import subprocess
import sys

TESS = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


def grab(video, t, out):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', out], check=True)
    return out


def ocr(path, psm, invert=False):
    from PIL import Image
    import numpy as np
    im = Image.open(path).convert('L')
    a = np.asarray(im)
    if invert:
        a = 255 - a
    tmp = path + '.ocr.png'
    Image.fromarray(a).save(tmp)
    r = subprocess.run([TESS, tmp, 'stdout', '--psm', str(psm)],
                       capture_output=True, text=True)
    os.remove(tmp)
    return r.stdout.strip()


def main():
    video, t = sys.argv[1], float(sys.argv[2])
    x, y, w, h = (int(v) for v in sys.argv[3:7])
    psm = 7
    invert = '--invert' in sys.argv
    scale = 1
    for a in sys.argv[7:]:
        if a.startswith('--scale'):
            scale = int(a.split('=')[1])
        elif a.isdigit():
            psm = int(a)
    base = os.path.dirname(os.path.abspath(video))
    tmp = 'frames/b23c_ocr_tmp.png'
    os.makedirs('frames', exist_ok=True)
    grab(video, t, tmp)
    from PIL import Image
    im = Image.open(tmp)
    im = im.crop((x, y, x + w, y + h))
    if scale > 1:
        im = im.resize((im.size[0] * scale, im.size[1] * scale), Image.LANCZOS)
    im.save(tmp)
    txt = ocr(tmp, psm, invert)
    print(txt)


if __name__ == '__main__':
    main()
