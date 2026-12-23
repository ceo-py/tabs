"""b23b_alt_survey.py - survey for the GuitarZero2Hero-style videos that have
no red-bar/white-sheet overlay (Issues, Brother).

Those videos draw the whole lesson in the top-right corner of the frame:
    red section title   y 118..158
    chord progression   y 165..300
    STRUMMING PATTERN   y 392..436 + pattern below

This samples the video, groups frames by the red title band (so a section
change is detected) and writes:
    frames/b23b_<id>/alt/f_*.png   - sampled frames
    frames/b23b_<id>/alt/s<n>.png  - one full-res crop per section
    frames/b23b_<id>/alt/survey.png- montage of those crops
    frames/b23b_<id>/alt/sections.json

Usage: py -3.14 b23b_alt_survey.py <video> <id> [interval]
"""
import hashlib
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'
TILE_W = 900

# region of the on-screen lesson overlay (right column of the frame)
REG = (1190, 100, 610, 460)     # x, y, w, h - title + chords + strumming
TITLE_BAND = (1150, 112, 700, 52)   # x, y, w, h - the red section title


def duration(video):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                          'format=duration', '-of', 'csv=p=0', video],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def sample(video, d, interval, outdir):
    os.makedirs(outdir, exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', video,
                    '-vf', 'fps=1/%d' % interval, outdir + '/f_%05d.png'],
                   check=True, capture_output=True)


def red_mask(im):
    a = np.asarray(im.convert('RGB')).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 110) & (g < 95) & (b < 95)


def fingerprint(im):
    x, y, w, h = TITLE_BAND
    m = red_mask(im)[y:y + h, x:x + w]
    return m if m.any() else None


def same(a, b):
    """compression noise changes a few pixels, so compare with a tolerance"""
    return (a == b).mean() >= 0.97


def crop(im, reg):
    return im.crop((reg[0], reg[1], reg[0] + reg[2], reg[1] + reg[3]))


def main():
    video, vid = sys.argv[1], sys.argv[2]
    interval = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    base = 'frames/b23b_%s/alt' % vid
    sample(video, duration(video), interval, base)

    frames = sorted(f for f in os.listdir(base) if f.startswith('f_'))
    secs = []
    for i, f in enumerate(frames):
        im = Image.open(os.path.join(base, f))
        fp = fingerprint(im)
        t = i * interval
        if secs and fp is not None and secs[-1]['fp'] is not None \
                and same(secs[-1]['fp'], fp):
            secs[-1]['end'] = t
            secs[-1]['frames'].append(f)
        else:
            secs.append({'fp': fp, 'start': t, 'end': t, 'frames': [f]})

    # merge neighbouring sections that share the same title (title row flickers
    # when the title is redrawn); keep only sections with a visible title
    merged = []
    for s in secs:
        if s['fp'] is None:
            continue
        if merged and merged[-1]['fp'] is not None and same(merged[-1]['fp'], s['fp']):
            merged[-1]['end'] = s['end']
            merged[-1]['frames'] += s['frames']
        else:
            merged.append(s)

    out = []
    for i, s in enumerate(merged):
        f = s['frames'][len(s['frames']) // 2]
        im = Image.open(os.path.join(base, f))
        c = crop(im, REG)
        c.save('%s/s%02d.png' % (base, i))
        out.append({'i': i, 't': s['frames'][len(s['frames']) // 2],
                    'ranges': '%d-%d' % (s['start'], s['end']),
                    'png': '%s/s%02d.png' % (base, i)})

    json.dump({'sections': out, 'reg': list(REG)},
              open(base + '/sections.json', 'w', encoding='utf-8'), indent=1)

    # montage
    ims = [Image.open(o['png']) for o in out]
    h = int(ims[0].size[1] * TILE_W / ims[0].size[0])
    font = ImageFont.truetype(F_BOLD, 22)
    mh = 34
    M = Image.new('RGB', (TILE_W, (h + mh) * len(ims)), (12, 12, 24))
    d = ImageDraw.Draw(M)
    for i, (o, im) in enumerate(zip(out, ims)):
        y = i * (h + mh)
        d.text((4, y + 4), '#%d  t=%s  reg=%s' % (o['i'], o['ranges'], REG),
               font=font, fill=(255, 220, 80))
        M.paste(im.resize((TILE_W, h), Image.LANCZOS), (0, y + mh))
    M.save(base + '/survey.png')
    print('%s sections=%d' % (vid, len(out)))
    for o in out:
        print('   #%d t=%s -> %s' % (o['i'], o['ranges'], o['png']))


if __name__ == '__main__':
    main()
