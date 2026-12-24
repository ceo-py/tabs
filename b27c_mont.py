"""b27c_mont.py - stack the TAB strip of one video at several timestamps.

    py -3.14 b27c_mont.py <ID> <y> <h> <t1> <t2> ...

Crops the strip band (full width) at each timestamp and stacks the rows so
one image shows how the tab scrolls through the video.
"""
import os
import subprocess
import sys

from PIL import Image


def main():
    vid = sys.argv[1]
    y, h = int(sys.argv[2]), int(sys.argv[3])
    times = [float(t) for t in sys.argv[4:]]
    tmp = 'frames/b27c_%s/mont' % vid
    os.makedirs(tmp, exist_ok=True)
    rows = []
    for t in times:
        out = os.path.join(tmp, 'm_%d.png' % int(t))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t,
                        '-i', 'dl/%s.mp4' % vid, '-frames:v', '1',
                        '-vf', 'crop=1920:%d:0:%d' % (h, y), out],
                       check=True, capture_output=True)
        rows.append((t, Image.open(out).convert('RGB')))
    W = max(r.size[0] for _, r in rows)
    H = sum(r.size[1] + 26 for _, r in rows)
    canvas = Image.new('RGB', (W, H), (30, 30, 30))
    from PIL import ImageDraw, ImageFont
    d = ImageDraw.Draw(canvas)
    fnt = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 20)
    yy = 0
    for t, im in rows:
        d.text((6, yy + 3), 't=%.1f' % t, font=fnt, fill=(255, 220, 0))
        canvas.paste(im, (0, yy + 26))
        yy += im.size[1] + 26
    out = 'frames/b27c_%s/montage.png' % vid
    canvas.save(out)
    print(out, canvas.size)


if __name__ == '__main__':
    main()
