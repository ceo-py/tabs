"""b25d_strip.py - stack one cropped region from every <step> seconds of a
video into a readable sheet, so the on-screen content over time can be read
with the image tool.

Uses the SAME ffmpeg invocation as b25d_build.py (-ss before -i), so what is
seen here is exactly what the card will show.

    py -3.14 b25d_strip.py <video> <x> <y> <w> <h> <out.png> [cols] [zoom] [step]
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'


def main():
    video = sys.argv[1]
    x, y, w, h = (int(v) for v in sys.argv[2:6])
    out = sys.argv[6]
    cols = int(sys.argv[7]) if len(sys.argv) > 7 else 4
    zoom = int(sys.argv[8]) if len(sys.argv) > 8 else 1
    step = int(sys.argv[9]) if len(sys.argv) > 9 else 5
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                                'format=duration', '-of', 'csv=p=0', video],
                               capture_output=True, text=True).stdout.strip())
    tmp = os.path.join(os.path.dirname(out) or '.', '_strip_tmp')
    os.makedirs(tmp, exist_ok=True)
    times = list(range(0, int(dur), step))
    tiles = []
    for t in times:
        f = os.path.join(tmp, 's_%05d.png' % t)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(t), '-i', video,
                        '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), f],
                       check=True, capture_output=True)
        tiles.append((t, f))
    tw, th = w * zoom, h * zoom
    lab = 18
    rows = (len(tiles) + cols - 1) // cols
    canvas = Image.new('RGB', (cols * (tw + 6) + 6, rows * (th + lab + 6) + 6), (25, 25, 25))
    d = ImageDraw.Draw(canvas)
    fnt = ImageFont.truetype(F_BOLD, 13)
    for i, (t, f) in enumerate(tiles):
        im = Image.open(f).convert('RGB')
        if zoom != 1:
            im = im.resize((tw, th), Image.LANCZOS)
        cx = 6 + (i % cols) * (tw + 6)
        cy = 6 + (i // cols) * (th + lab + 6)
        canvas.paste(im, (cx, cy))
        d.text((cx + 2, cy + th + 2), 't=%ds' % t, font=fnt, fill=(255, 220, 0))
    canvas.save(out)
    print('saved', out, canvas.size, 'tiles=%d' % len(tiles))


if __name__ == '__main__':
    main()
