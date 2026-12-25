"""b29c_probe.py - frame grid for one Red Hot Chili Peppers source video.

Dumps frames every <interval> seconds into frames/b29c_<ID>/p/ and builds a
labelled contact sheet frames/b29c_<ID>/grid.png so the layout of an
arbitrary channel can be read with the image tool.

    py -3.14 b29c_probe.py <ID> [interval]
"""
import glob
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

N = '29c'
F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'
TW, TH, LAB = 320, 200, 22


def main():
    vid = sys.argv[1]
    interval = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
    video = 'dl/%s.mp4' % vid
    if not os.path.exists(video):
        sys.exit('no video: ' + video)
    base = 'frames/b%s_%s' % (N, vid)
    tmpd = base + '/p'
    os.makedirs(tmpd, exist_ok=True)
    for f in os.listdir(tmpd):
        os.remove(os.path.join(tmpd, f))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', video, '-vf',
                    'fps=1/%.4f' % interval, os.path.join(tmpd, 'p_%04d.png')],
                   check=True, capture_output=True)
    files = sorted(glob.glob(os.path.join(tmpd, '*.png')))
    cols = 6
    rows = (len(files) + cols - 1) // cols
    canvas = Image.new('RGB', (cols * TW, rows * (TH + LAB)), (20, 20, 20))
    d = ImageDraw.Draw(canvas)
    fnt = ImageFont.truetype(F_BOLD, 16)
    for i, f in enumerate(files):
        im = Image.open(f).convert('RGB').resize((TW, TH))
        x = (i % cols) * TW
        y = (i // cols) * (TH + LAB)
        canvas.paste(im, (x, y))
        d.rectangle([x, y + TH, x + TW, y + TH + LAB], fill=(0, 0, 0))
        d.text((x + 5, y + TH + 3), 't=%.0fs  %s' % (i * interval, os.path.basename(f)),
               font=fnt, fill=(255, 220, 0))
    canvas.save(base + '/grid.png')
    with open(base + '/index.txt', 'w', encoding='utf-8') as fh:
        for i, f in enumerate(files):
            fh.write('%.1f  %s\n' % (i * interval, f))
    print('%s frames=%d grid=%s' % (vid, len(files), base + '/grid.png'))


if __name__ == '__main__':
    main()
