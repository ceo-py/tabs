# -*- coding: utf-8 -*-
"""Create the four b25 namespace helpers (probe / build / compose) for the
Green Day batch.

Every agent works in its own namespace (b26a .. b26d) and owns its copy of
these helpers; the shared files (card.py, compose_lib.py, survey.py,
montage.py, b13_*.py, b2*_*.py, import_cards.py, site_build.py, songs.json)
are never modified.

    py -3.14 _b25_mkns.py
"""
import os

R = os.path.dirname(os.path.abspath(__file__))

PROBE = '''"""b{N}_probe.py - frame grid for one Nirvana source video.

Dumps frames every <interval> seconds into frames/b{N}_<ID>/p/ and builds a
labelled contact sheet frames/b{N}_<ID>/grid.png so the layout of an
arbitrary channel can be read with the image tool.

    py -3.14 b{N}_probe.py <ID> [interval]
"""
import glob
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

N = '{N}'
F_BOLD = r'C:\\Windows\\Fonts\\arialbd.ttf'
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
            fh.write('%.1f  %s\\n' % (i * interval, f))
    print('%s frames=%d grid=%s' % (vid, len(files), base + '/grid.png'))


if __name__ == '__main__':
    main()
'''

BUILD = '''"""b{N}_build.py - build the Nirvana cards of namespace b{N} from the specs.

    py -3.14 b{N}_build.py <ID> [<ID> ...]
"""
import glob
import json
import os
import subprocess
import sys

SPEC_DIR = 'b{N}_spec'


def pick_video(vid):
    for c in ('dl/%s.mp4' % vid, 'dl/w4_%s.mp4' % vid, 'dl/gz_%s.mp4' % vid):
        if os.path.exists(c) and os.path.getsize(c) > 1000000:
            return c
    return None


def crop(video, t, bbox, out):
    x, y, w, h = bbox
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
           '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), out]
    subprocess.run(cmd, check=True, capture_output=True)


def render(vid, s):
    from b{N}_compose import make_card
    video = pick_video(vid)
    if not video:
        print('NO VIDEO for', vid)
        return
    sections = []
    for p in s['panels']:
        out = p['png']
        crop(video, p['t'], p['bbox'], out)
        sections.append((p['label'], [out]))
    make_card(vid, s['title'], s['subtitle'], sections, note=s.get('note'),
              out_path=s['out'], source=s.get('source', ''))
    print('CARD', s['out'])


def main():
    ids = []
    for f in sorted(glob.glob(os.path.join(SPEC_DIR, '*.json'))):
        ids.append(os.path.splitext(os.path.basename(f))[0])
    for vid in (sys.argv[1:] or ids):
        spec = json.load(open(os.path.join(SPEC_DIR, vid + '.json'), encoding='utf-8'))
        render(vid, spec)


if __name__ == '__main__':
    main()
'''

COMPOSE = '''"""b{N}_compose.py - private card composer for namespace b{N} (Green Day batch).

Same look as b23d_compose.py; the shared card.py / compose_lib.py are NOT
modified.  The footer source label is passed per card because this batch
mixes 12 different source channels.
"""
import re
import os
from PIL import Image, ImageDraw, ImageFont

BG = (17, 17, 33)
CARD = (31, 31, 56)
CYAN = (86, 214, 232)
WHITE = (245, 245, 250)
DIM = (165, 165, 192)
LINK = (120, 190, 255)
RULE = (62, 62, 100)

F_BOLD = r'C:\\Windows\\Fonts\\arialbd.ttf'
F_REG = r'C:\\Windows\\Fonts\\arial.ttf'

SOURCE = ''


def font(path, size):
    return ImageFont.truetype(path, size)


def rounded_card(img, pad=24, radius=18, bg=CARD):
    img = img.convert('RGB')
    w, h = img.size
    card = Image.new('RGB', (w + pad * 2, h + pad * 2), bg)
    mask = Image.new('L', card.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, card.size[0] - 1, card.size[1] - 1],
                                           radius=radius, fill=255)
    card.paste(img, (pad, pad))
    out = Image.new('RGBA', card.size, (0, 0, 0, 0))
    out.paste(card, (0, 0), mask)
    return out


def wrap_note(note, font, max_w):
    # keep the multi-space separators between the note fields readable
    note = re.sub(r'\\s{2,}', ' \\u00b7 ', note)
    words = note.split(' ')
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if font.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def build(path_out, title, subtitle, sections, link, min_width=1400,
          title_size=72, sub_size=36, gap=32, pad=56, note=None,
          source=SOURCE):
    head_h = 230
    body = []
    body_w = 0
    body_h = 0
    for label, imgs in sections:
        row = [rounded_card(im) for im in imgs]
        h = max(c.size[1] for c in row)
        w = sum(c.size[0] for c in row) + gap * (len(row) - 1)
        body_w = max(body_w, w)
        body_h += h + (62 if label else 0) + gap
        body.append((label, row, h))

    W = max(min_width, body_w + pad * 2)
    note_lines = []
    if note:
        nf = font(F_REG, 24)
        note_lines = wrap_note(note, nf, W - pad * 2)
    note_extra = 32 * max(0, len(note_lines) - 1)
    H = head_h + body_h + pad + (56 + 32 * len(note_lines) + note_extra if note else 0)

    canvas = Image.new('RGBA', (W, H), BG + (255,))
    d = ImageDraw.Draw(canvas)

    avail = W - pad * 2
    while title_size > 30:
        f = font(F_BOLD, title_size)
        if d.textlength(title, font=f) <= avail:
            break
        title_size -= 2
    while sub_size > 20:
        f = font(F_REG, sub_size)
        if d.textlength(subtitle, font=f) <= avail:
            break
        sub_size -= 2
    d.text((pad, 42), title, font=font(F_BOLD, title_size), fill=CYAN)
    d.text((pad + 3, 42 + title_size + 20), subtitle, font=font(F_REG, sub_size), fill=DIM)
    d.line([(pad, head_h - 40), (W - pad, head_h - 40)], fill=RULE, width=2)

    y = head_h
    for label, row, h in body:
        if label:
            d.text((pad, y), label, font=font(F_BOLD, 32), fill=WHITE)
            y += 60
        x = pad
        for c in row:
            canvas.paste(c, (x, y), c)
            x += c.size[0] + gap
        y += h + gap

    ly = H - (112 + note_extra if note else 62)
    d.polygon([(pad, ly + 4), (pad, ly + 32), (pad + 22, ly + 18)], fill=LINK)
    d.text((pad + 40, ly + 2), link, font=font(F_BOLD, 32), fill=LINK)
    sf = font(F_REG, 24)
    if source:
        d.text((W - pad - d.textlength(source, font=sf), ly + 7), source,
               font=sf, fill=(105, 105, 138))
    if note:
        ny = ly + 52
        for ln in note_lines:
            d.text((pad, ny), ln, font=font(F_REG, 24), fill=(120, 120, 152))
            ny += 32

    canvas.convert('RGB').save(path_out, quality=96)
    print('saved', path_out, canvas.size)


def make_card(video_id, title, subtitle, sections, note, out_path, source=''):
    """sections: list of (label, [crop_png_path, ...])"""
    url = 'https://www.youtube.com/watch?v=' + video_id
    secs = []
    for label, paths in sections:
        imgs = [Image.open(p).convert('RGB') for p in paths]
        secs.append((label, imgs))
    out = out_path if os.path.isabs(out_path) else os.path.normpath(out_path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    build(out, title, subtitle, secs, url, note=note, min_width=1400, source=source)
    return out
'''


def main():
    for n in ('a', 'b', 'c', 'd'):
        for name, tmpl in (('probe', PROBE), ('build', BUILD), ('compose', COMPOSE)):
            p = os.path.join(R, 'b26%s_%s.py' % (n, name))
            with open(p, 'w', encoding='utf-8') as f:
                f.write(tmpl.replace('{N}', n))
            print('wrote', os.path.basename(p))


if __name__ == '__main__':
    main()
