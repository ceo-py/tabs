"""b23c_strip.py - montage of one region sampled across the whole video.

Usage: py -3.14 b23c_strip.py <video> <x> <y> <w> <h> <step> <out.png> [rot]
rot=90 rotates the crop -90 deg (for vertical lettering), rot=-1 flips it.
Each sample is captioned with its timestamp, so one image gives the whole
label / content timeline of the video.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'


def dur(video):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                        'format=duration', '-of', 'csv=p=0', video],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def main():
    video = sys.argv[1]
    x, y, w, h = (int(a) for a in sys.argv[2:6])
    step = float(sys.argv[6])
    out = sys.argv[7]
    rot = int(sys.argv[8]) if len(sys.argv) > 8 else 0
    tmp = 'frames/b23c_strip_tmp.png'
    total = dur(video)
    tiles = []
    t = 0.0
    while t <= total:
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                        '-frames:v', '1', tmp], check=True)
        im = Image.open(tmp).convert('RGB').crop((x, y, x + w, y + h))
        if rot == 90:
            im = im.rotate(-90, expand=True)
        elif rot == -1:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        tiles.append((t, im))
        t += step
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
    print('saved', out, canvas.size, 'samples=%d' % len(tiles))


if __name__ == '__main__':
    main()
