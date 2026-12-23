"""b23c_zoom.py - stack the same region from several timestamps, scaled up.

Usage: py -3.14 b23c_zoom.py <video> <t1,t2,...> <x> <y> <w> <h> <scale> <out.png>
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'


def main():
    video = sys.argv[1]
    ts = [float(v) for v in sys.argv[2].split(',')]
    x, y, w, h = (int(a) for a in sys.argv[3:7])
    scale = float(sys.argv[7])
    out = sys.argv[8]
    tmp = 'frames/b23c_zoom_tmp.png'
    tiles = []
    for t in ts:
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                        '-frames:v', '1', tmp], check=True)
        im = Image.open(tmp).convert('RGB').crop((x, y, x + w, y + h))
        im = im.resize((int(im.size[0] * scale), int(im.size[1] * scale)), Image.LANCZOS)
        tiles.append((t, im))
    W = max(ti.size[0] for _, ti in tiles) + 12
    H = sum(ti.size[1] + 26 for _, ti in tiles)
    canvas = Image.new('RGB', (W, H), (18, 18, 18))
    d = ImageDraw.Draw(canvas)
    fnt = ImageFont.truetype(F_BOLD, 18)
    yy = 0
    for t, ti in tiles:
        d.rectangle([0, yy, W, yy + 25], fill=(0, 0, 0))
        d.text((5, yy + 3), 't=%.1f' % t, font=fnt, fill=(255, 210, 0))
        canvas.paste(ti, (6, yy + 26))
        yy += ti.size[1] + 26
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    canvas.save(out)
    print('saved', out, canvas.size)


if __name__ == '__main__':
    main()
