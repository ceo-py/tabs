"""b25d_titles.py - find "title card" frames in a video (near-black frames
where a section title is written) and stack the text region so the titles can
be read with the image tool.

    py -3.14 b25d_titles.py <video> <out.png> [top_frac] [fps]
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'


def main():
    video = sys.argv[1]
    out = sys.argv[2]
    top_frac = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
    fps = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    W, H = 192, 108
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vf',
                          'fps=%g,scale=%d:%d' % (fps, W, H), '-f', 'rawvideo',
                          '-pix_fmt', 'gray', '-'], check=True,
                         capture_output=True).stdout
    n = len(raw) // (W * H)
    a = np.frombuffer(raw[:n * W * H], np.uint8).reshape(n, H, W)
    band = a[:, :int(H * top_frac), :]
    means = band.mean(axis=(1, 2))
    dark = [i for i in range(n) if means[i] < 12]
    print('frames=%d  dark=%s' % (n, [(round(i / fps, 1), round(float(means[i]), 1)) for i in dark]))
    if not dark:
        return
    # group consecutive dark frames into runs
    runs = []
    for i in dark:
        if runs and i - runs[-1][-1] <= 2:
            runs[-1].append(i)
        else:
            runs.append([i])
    picks = [r[0] for r in runs]
    tmp = os.path.join(os.path.dirname(out) or '.', '_title_tmp')
    os.makedirs(tmp, exist_ok=True)
    tiles = []
    for i in picks:
        t = round(i / fps, 2)
        f = os.path.join(tmp, 't_%06d.png' % i)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(t), '-i', video,
                        '-frames:v', '1', '-vf', 'crop=1920:%d:0:0' % (int(1080 * top_frac)),
                        f], check=True, capture_output=True)
        tiles.append((t, f))
    tw, th = 960, int(540 * top_frac)
    cols = 2
    rows = (len(tiles) + cols - 1) // cols
    canvas = Image.new('RGB', (cols * (tw + 6) + 6, rows * (th + 18 + 6) + 6), (25, 25, 25))
    d = ImageDraw.Draw(canvas)
    fnt = ImageFont.truetype(F_BOLD, 13)
    for i, (t, f) in enumerate(tiles):
        im = Image.open(f).convert('RGB').resize((tw, th))
        cx = 6 + (i % cols) * (tw + 6)
        cy = 6 + (i // cols) * (th + 18 + 6)
        canvas.paste(im, (cx, cy))
        d.text((cx + 2, cy + th + 2), 't=%s' % t, font=fnt, fill=(255, 220, 0))
    canvas.save(out)
    print('saved', out, canvas.size, 'runs=%d' % len(runs))


if __name__ == '__main__':
    main()
