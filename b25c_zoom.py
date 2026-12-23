"""b25c_zoom.py - crop + upscale a region of a source video at several timestamps.

    py -3.14 b25c_zoom.py <ID> <t0> <t1> <step> <x> <y> <w> <h> <zoom> <out.png>

Writes one labelled contact sheet: each row is the region (x,y,w,h) cropped from
the frame at that timestamp and upscaled with LANCZOS.  Used to READ the tiny
tab/chord text of the low-resolution sources.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'
LAB_W = 92


def grab(vid, t, box, out):
    x, y, w, h = box
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t,
                    '-i', 'dl/%s.mp4' % vid, '-frames:v', '1',
                    '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), out],
                   check=True, capture_output=True)


def main():
    vid = sys.argv[1]
    t0, t1, step = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
    x, y, w, h = (int(v) for v in sys.argv[5:9])
    zoom = float(sys.argv[9])
    out = sys.argv[10]
    tmp = 'frames/b25c_%s/z_tmp_%s.png' % (vid, os.path.basename(out))
    os.makedirs(os.path.dirname(tmp), exist_ok=True)

    ts, row = [], []
    t = t0
    while t <= t1 + 1e-6:
        ts.append(t)
        grab(vid, t, (x, y, w, h), tmp)
        row.append(Image.open(tmp).convert('RGB'))
        t += step

    cw, ch = int(w * zoom), int(h * zoom)
    maxw = 1900
    if cw + LAB_W > maxw:
        k = (maxw - LAB_W) / float(cw)
        cw, ch = int(cw * k), int(ch * k)
    sheet = Image.new('RGB', (LAB_W + cw, len(row) * ch), (10, 10, 10))
    d = ImageDraw.Draw(sheet)
    fnt = ImageFont.truetype(F_BOLD, 18)
    for i, (tt, im) in enumerate(zip(ts, row)):
        im = im.resize((cw, ch), Image.LANCZOS)
        sheet.paste(im, (LAB_W, i * ch))
        d.text((6, i * ch + ch // 2 - 10), 't=%.1f' % tt, font=fnt,
               fill=(255, 220, 0))
    sheet.save(out)
    os.remove(tmp)
    print('saved', out, sheet.size, 'rows=%d' % len(row))


if __name__ == '__main__':
    main()
