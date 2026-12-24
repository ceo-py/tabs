"""b28a_stack.py - stack the notation band of several timestamps into one image.

Used to scan the whole sheet of a video for chord names / junk with a single
image read instead of one read per timestamp.

    py -3.14 b28a_stack.py <ID> <y> <h> <t> <t> ...
"""
import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'
TW = 1400


def frame(vid, t):
    out = 'frames/b28a_%s/f_%s.png' % (vid, t)
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', t, '-i',
                        'dl/%s.mp4' % vid, '-frames:v', '1', out],
                       check=True, capture_output=True)
    return out


def main():
    vid, y, h = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    times = sys.argv[4:]
    tiles = []
    for t in times:
        im = Image.open(frame(vid, t)).convert('RGB').crop((0, y, 1920, y + h))
        im = im.resize((TW, int(h * TW / 1920)))
        tiles.append((t, im))
    th = tiles[0][1].size[1]
    lab = 26
    canvas = Image.new('RGB', (TW, len(tiles) * (th + lab)), (20, 20, 20))
    d = ImageDraw.Draw(canvas)
    fnt = ImageFont.truetype(F_BOLD, 20)
    for i, (t, im) in enumerate(tiles):
        top = i * (th + lab)
        canvas.paste(im, (0, top))
        d.rectangle([0, top + th, TW, top + th + lab], fill=(0, 0, 0))
        d.text((6, top + th + 3), 't=%s' % t, font=fnt, fill=(255, 220, 0))
    out = 'frames/b28a_%s/stack.png' % vid
    canvas.save(out)
    print(out, canvas.size)


if __name__ == '__main__':
    main()
