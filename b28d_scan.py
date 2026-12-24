"""b28d_scan.py - stack the notation band of one video over several timestamps.

Used to read chord names / section titles off the sheet strip of an arbitrary
channel without opening dozens of full frames.

    py -3.14 b28d_scan.py <ID> <y0> <y1> <t1,t2,...> [out.png] [scale]
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'


def main():
    vid = sys.argv[1]
    y0, y1 = int(sys.argv[2]), int(sys.argv[3])
    times = [float(x) for x in sys.argv[4].split(',')]
    out = sys.argv[5] if len(sys.argv) > 5 else 'frames/b28d_%s/band.png' % vid
    scale = float(sys.argv[6]) if len(sys.argv) > 6 else 0.75
    base = os.path.dirname(out)
    os.makedirs(base, exist_ok=True)
    tiles = []
    out_w = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams',
                                'v:0', '-show_entries', 'stream=width',
                                '-of', 'csv=p=0', 'dl/%s.mp4' % vid],
                               check=True, capture_output=True,
                               text=True).stdout.strip().split(',')[0])
    for t in times:
        tmp = os.path.join(base, '_band_%s.png' % t)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(t), '-i',
                        'dl/%s.mp4' % vid, '-frames:v', '1',
                        '-vf', 'crop=%d:%d:0:%d' % (out_w, y1 - y0, y0), tmp],
                       check=True, capture_output=True)
        im = Image.open(tmp).convert('RGB')
        if scale != 1:
            im = im.resize((int(im.size[0] * scale), int(im.size[1] * scale)))
        tiles.append((t, im))
        os.remove(tmp)
    w = max(i.size[0] for _, i in tiles)
    lab = 22
    h = sum(i.size[1] + lab for _, i in tiles)
    canvas = Image.new('RGB', (w, h), (20, 20, 20))
    d = ImageDraw.Draw(canvas)
    fnt = ImageFont.truetype(F_BOLD, 15)
    y = 0
    for t, im in tiles:
        d.text((5, y + 3), 't=%.1fs' % t, font=fnt, fill=(255, 220, 0))
        canvas.paste(im, (0, y + lab))
        y += im.size[1] + lab
    canvas.save(out)
    print('saved', out, canvas.size)


if __name__ == '__main__':
    main()
