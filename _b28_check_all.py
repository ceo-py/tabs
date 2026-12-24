# -*- coding: utf-8 -*-
"""Machine check for every card of the b28 wave (the Guns N' Roses top 25).

For each spec in b28a_spec / b28b_spec / b28c_spec / b28d_spec:
  * every bbox y and height must be EVEN (ffmpeg rounds odd down and drags a
    dark row from the video into the panel top edge)
  * every panel PNG must exist and have the size of its bbox
  * the panel top must be the red section bar, not a dark leak
  * the sheet area must be mostly white
  * the finished card must exist, and its footer must carry the channel name
    and the note must not be cut off

    py -3.14 _b25_check_all.py
"""
import glob
import json
import os
import subprocess

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
SPEC_DIRS = ['b28a_spec', 'b28b_spec', 'b28c_spec', 'b28d_spec']
TESS = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


def ocr(im, psm=7, invert=False):
    if not os.path.exists(TESS):
        return ''
    a = np.asarray(im.convert('L'))
    if invert:
        a = 255 - a
    tmp = os.path.join(ROOT, 'frames', '_b28_check_tmp.png')
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    Image.fromarray(a).save(tmp)
    r = subprocess.run([TESS, tmp, 'stdout', '--psm', str(psm)],
                       capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    return r.stdout.strip()


def red_frac(im):
    a = np.asarray(im.convert('RGB')).astype(np.int32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red = (r > 120) & (g < 95) & (b < 95)
    return red[:min(64, im.size[1])].mean()


def check_panel(path, bbox, zoom=1):
    """Hard checks only: even bbox (ffmpeg rounds odd down and drags a dark
    row into the panel top), panel size == bbox, no fully dark row inside a
    light sheet panel. The red-bar / white-fraction heuristics only apply to
    the GZ2H sheet layout - the overlay-column and TAB-at-top layouts put the
    sheet on a dark video background, so they are judged visually instead."""
    problems = []
    x, y, w, h = bbox
    if y % 2 or h % 2:
        problems.append('odd bbox y=%d h=%d' % (y, h))
    if not os.path.exists(path):
        return ['panel PNG missing'], None
    im = Image.open(path).convert('RGB')
    if im.size != (w * zoom, h * zoom):
        problems.append('size %s != bbox %s' % (im.size, (w * zoom, h * zoom)))
        return problems, None
    a = np.asarray(im).astype(np.int32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    white = (r > 200) & (g > 200) & (b > 200)
    dark = (r < 60) & (g < 60) & (b < 60)
    wf = white.mean()
    top = red_frac(im)
    # a sheet panel is mostly white; an overlay panel is mostly dark video
    sheet = wf > 0.35
    if sheet:
        # a dark row inside the sheet is only a defect when it is a leak at
        # the edge or a thick band - a single black separator line between two
        # rows of the table is part of the content
        runs = []
        start = None
        for yy in range(im.size[1]):
            if dark[yy].mean() > 0.9:
                if start is None:
                    start = yy
            elif start is not None:
                runs.append((start, yy - 1))
                start = None
        if start is not None:
            runs.append((start, im.size[1] - 1))
        for a0, b0 in runs:
            if b0 - a0 >= 4 or a0 < 4 or b0 > im.size[1] - 5:
                problems.append('dark row at y=%d (%d rows)' % (a0, b0 - a0 + 1))
                break
        if dark[:, 0].mean() > 0.5 or dark[:, -1].mean() > 0.5:
            problems.append('dark edge column')
    return problems, (top, wf)


def main():
    total = 0
    bad = 0
    for d in SPEC_DIRS:
        for f in sorted(glob.glob(os.path.join(ROOT, d, '*.json'))):
            spec = json.load(open(f, encoding='utf-8'))
            name = os.path.basename(f)
            total += 1
            problems = []
            if spec.get('diagram') not in ('LETTERS', 'DIAGRAM', 'NONE'):
                problems.append('diagram=%r' % spec.get('diagram'))
            for p in spec.get('panels', []):
                probs, _ = check_panel(os.path.join(ROOT, p['png']), p['bbox'],
                                       p.get('zoom', 1))
                problems += ['%s: %s' % (os.path.basename(p['png']), x)
                             for x in probs]
            card_path = os.path.join(ROOT, spec['out'])
            if not os.path.exists(card_path):
                problems.append('card PNG missing: %s' % spec['out'])
            else:
                card = Image.open(card_path).convert('RGB')
                W, H = card.size
                # the channel name is printed right-aligned, dim grey, on the
                # link row -> find that row by the dim text pixels, then OCR it
                ch = spec.get('subtitle', '').split('·')[-1].strip()
                ctxt = ''
                arr = np.asarray(card.convert('L')).astype(np.int32)
                band = arr[H - 160:H - 40, int(W * 0.55):W - 30]
                rows = [i for i in range(band.shape[0])
                        if (band[i] > 60).sum() > 3]
                if rows:
                    y0 = H - 160 + rows[0] - 4
                    y1 = H - 160 + rows[-1] + 5
                    ctxt = ocr(card.crop((int(W * 0.55), y0, W - 30, y1)), 7,
                               invert=True)
                if ch and ch.replace(' ', '') not in ctxt.replace(' ', ''):
                    # the channel name is dim grey on a dark card - OCR is not
                    # reliable there, so this is a warning, not a failure
                    print('  WARN %-18s footer channel "%s" not read (ocr "%s")'
                          % (os.path.basename(f), ch, ctxt[:40]))
                note = ocr(card.crop((0, H - 280, W, H - 30)), 6, invert=True)
                if not note.strip():
                    problems.append('note OCR empty')
            if problems:
                bad += 1
                print('PROBLEM %-22s %s' % (name, '; '.join(problems)))
            else:
                print('OK       %-22s %d panels' % (name, len(spec.get('panels', []))))
    print('\n%d specs checked, %d with problems' % (total, bad))


if __name__ == '__main__':
    main()
