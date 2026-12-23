"""b26b_strip.py - stack cropped strips of exact frames so TAB text can be read.

    py -3.14 b26b_strip.py <ID> <out.png> <y0> <h> <x0> <x1> <t1> <t2> ...

Each timestamp is extracted with the same -ss seek the builder uses, cropped to
the given box, scaled to the same width and stacked vertically with a label.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'


def main():
    vid, out = sys.argv[1], sys.argv[2]
    y0, h, x0, x1 = (int(v) for v in sys.argv[3:7])
    times = [float(t) for t in sys.argv[7:-1]]
    scale = float(sys.argv[-1])
    tmp = 'frames/b26b_%s/_strip.png' % vid
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    strips = []
    for t in times:
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t,
                        '-i', 'dl/%s.mp4' % vid, '-frames:v', '1', tmp],
                       check=True, capture_output=True)
        im = Image.open(tmp).convert('RGB').crop((x0, y0, x1, y0 + h))
        if scale != 1:
            im = im.resize((int(im.size[0] * scale), int(im.size[1] * scale)),
                           Image.LANCZOS)
        strips.append((t, im))
    tw = max(im.size[0] for _, im in strips)
    lab = 26
    canvas = Image.new('RGB', (tw + 90, (strips[0][1].size[1] + lab) * len(strips)),
                       (20, 20, 20))
    d = ImageDraw.Draw(canvas)
    fnt = ImageFont.truetype(F_BOLD, 18)
    for i, (t, im) in enumerate(strips):
        y = i * (im.size[1] + lab)
        d.text((4, y + 4), 't=%.1f' % t, font=fnt, fill=(255, 220, 0))
        canvas.paste(im, (90, y + lab))
    canvas.save(out)
    print(out, canvas.size)


if __name__ == '__main__':
    main()
