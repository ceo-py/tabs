"""b23d_strip.py - stack crops of one video region over time (namespace b23d).

Usage: py -3.14 b23d_strip.py <video> <id> <x> <y> <w> <h> <t0> <t1> <step> [rot]

Writes frames/b23d_<id>/strip.png: one row per timestamp, the region cropped
out of the frame, with the timestamp printed on the left.  Reading that single
image gives the section titles and when they change.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'
ROW_W = 760
LABEL_W = 96


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    video, vid = sys.argv[1], sys.argv[2]
    x, y, w, h = (int(a) for a in sys.argv[3:7])
    t0, t1, step = (float(a) for a in sys.argv[7:10])
    rot = len(sys.argv) > 10 and sys.argv[10] == 'rot'
    base = 'frames/b23d_%s' % vid
    os.makedirs(base, exist_ok=True)
    tmp = base + '/_strip.png'
    rows = []
    t = t0
    while t <= t1 + 1e-6:
        cmd = ['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
               '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), tmp]
        subprocess.run(cmd, check=True, capture_output=True)
        im = Image.open(tmp).convert('RGB')
        if rot:
            im = im.rotate(-90, expand=True)
        rows.append((t, im))
        t += step
    row_h = max(1, int(ROW_W * max(im.size[1] for _, im in rows) /
                       max(im.size[0] for _, im in rows)))
    W = LABEL_W + ROW_W
    canvas = Image.new('RGB', (W, row_h * len(rows)), (18, 18, 18))
    d = ImageDraw.Draw(canvas)
    fnt = ImageFont.truetype(F_BOLD, 20)
    for i, (t, im) in enumerate(rows):
        d.text((4, i * row_h + row_h // 2 - 10), 't=%g' % t, font=fnt, fill=(255, 210, 0))
        im = im.resize((ROW_W, max(1, int(im.size[1] * ROW_W / im.size[0]))),
                       Image.LANCZOS)
        canvas.paste(im, (LABEL_W, i * row_h))
    canvas.save(base + '/strip.png')
    print('rows=%d -> %s/strip.png' % (len(rows), base))


if __name__ == '__main__':
    main()
