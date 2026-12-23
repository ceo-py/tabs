"""b23b_titles.py - crop the red section-title bar of a GZ2H video at many
timestamps and stack the strips into one readable image.

    py -3.14 b23b_titles.py <video> <id> "<t1,t2,...>" [x] [w]

Writes frames/b23b_<id>/titles.png
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'


def crop(video, t, x, y, w, h, out):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                    '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), out],
                   check=True, capture_output=True)


def main():
    video, vid = sys.argv[1], sys.argv[2]
    times = [float(t) for t in sys.argv[3].split(',')]
    x = int(sys.argv[4]) if len(sys.argv) > 4 else 248
    w = int(sys.argv[5]) if len(sys.argv) > 5 else 1672
    y = int(sys.argv[6]) if len(sys.argv) > 6 else 560
    h = int(sys.argv[7]) if len(sys.argv) > 7 else 64
    base = 'frames/b23b_%s' % vid
    os.makedirs(base, exist_ok=True)
    tmp = base + '/_t.png'
    strips = []
    for t in times:
        crop(video, t, x, y, w, h, tmp)
        strips.append((t, Image.open(tmp).convert('RGB')))

    TW = 900
    font = ImageFont.truetype(F_BOLD, 20)
    th = int(h * TW / w)
    ch = 28
    M = Image.new('RGB', (TW, (th + ch) * len(strips)), (12, 12, 24))
    d = ImageDraw.Draw(M)
    for i, (t, im) in enumerate(strips):
        y0 = i * (th + ch)
        d.text((4, y0 + 4), 't=%g' % t, font=font, fill=(255, 220, 80))
        M.paste(im.resize((TW, th), Image.LANCZOS), (0, y0 + ch))
    out = base + '/' + (sys.argv[8] if len(sys.argv) > 8 else 'titles.png')
    M.save(out)
    print('saved', out, M.size)


if __name__ == '__main__':
    main()
