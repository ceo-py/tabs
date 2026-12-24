"""tabstrip.py - shared detector for the "TAB strip" channels.

Finds the six-line dashed staff of a full-width black TAB strip that sits over
the video (Dotti Brothers and friends), measures its geometry, picks the
seconds where it is on screen and free of video bleed, and writes:

  frames/det_<ID>/panels.json   ready spec fields (label / t / bbox / png)
  frames/det_<ID>/panels/*.png the cropped panels, cut with the SAME -ss seek
                               the builder uses
  frames/det_<ID>/sheet.png     ONE contact sheet - the agent reads this
                               instead of walking the video frame by frame
  frames/det_<ID>/panels.txt   one line per panel: t, bbox, where the tuning
                               column sits

    py -3.14 tabstrip.py <VIDEO_ID> [--width 1400] [--max 4]

Why select= and not fps=: fps= renumbers its output, so the frame index is
NOT the second in the video - measured on 7a8CDkHeBss, fps=1/20 index 1 is
really t=20.5, index 2 really t=43.75. select='not(mod(n,K))' keeps the
source PTS, and with -fps_mode passthrough the kept frame k is pixel-identical
to the source frame at t = k*K/fps (verified mad 0.00).

-shortcut: the strip must be a wide dashed 6-line staff near the bottom of the
frame. A channel with a different layout (GZ2H's white sheet, a Guitar-Pro
score) is not handled - measure those by hand.
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

F_BOLD = r'C:\Windows\Fonts\arialbd.ttf'
AW = 960          # analysis width (half of 1080p)
INK = 45          # a pixel brighter than this counts as ink
ROW_FRAC = 0.35   # a staff row covers this much of the width
MIN_RUNS = 4      # dashes per row at half res (a solid bright area has 1)
MARGIN = 14       # rows kept above the top and below the bottom staff line
BAND_FRAC = 0.72  # the strip lives in the bottom ~28% of the frame


def band_top(H):
    """where the strip may start, in source pixels - scales with the frame"""
    return int(H * BAND_FRAC)


def probe(video):
    def q(args):
        return subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0']
                              + args + [video], capture_output=True,
                              text=True).stdout.strip()
    rate = q(['-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0']).split(',')[0]
    num, den = rate.split('/')
    w, h = q(['-show_entries', 'stream=width,height', '-of', 'csv=p=0']).split(',')[:2]
    st = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=start_time',
                         '-of', 'csv=p=0', video], capture_output=True, text=True).stdout.strip()
    return float(num) / float(den), float(st or 0), int(w), int(h)


def runs_in(row):
    """number of ink runs (dashes) in one row"""
    r = 0
    prev = 0
    for v in row:
        if v and not prev:
            r += 1
        prev = v
    return r


def staff_rows(band):
    """-> the six staff rows (indices inside band), or None.

    A staff row is a long dashed line: many short ink runs spread over most
    of the width. A solid bright area (a shirt, a face) is one long run and
    is rejected by the run count.

    A TAB strip's six lines are evenly spaced and the gap between them is
    24..42 px at full res. A Guitar-Pro score has a tighter, flatter staff
    (22 px) and a standard-notation page has none - both are rejected here
    so the detector refuses them instead of cropping the wrong thing.
    """
    h, w = band.shape
    ink = band > INK
    rows = []
    for y in range(h):
        if ink[y].sum() >= ROW_FRAC * w and runs_in(ink[y]) >= MIN_RUNS:
            rows.append(y)
    groups = []
    for y in rows:
        if groups and y - groups[-1][-1] <= 2:
            groups[-1].append(y)
        else:
            groups.append([y])
    # a group touching the crop edge is video content, not a staff line
    groups = [g for g in groups if g[0] > 2 and g[-1] < h - 3]
    if len(groups) < 6:
        return None
    # the tightest run of six evenly spaced groups is the staff
    best = None
    for i in range(len(groups) - 5):
        six = groups[i:i + 6]
        gaps = [six[k + 1][0] - six[k][0] for k in range(5)]
        spread = max(gaps) - min(gaps)
        if best is None or spread < best[0]:
            best = (spread, six)
    spread, six = best
    centres = [(g[0] + g[-1]) // 2 for g in six]
    gaps = [centres[k + 1] - centres[k] for k in range(5)]
    # the band is analysed at half res: a strip's gap is 12..21 scaled px
    if spread > 3 or min(gaps) < 11 or max(gaps) > 22:
        return None
    return centres


def scan(video, fps, start, W, H):
    """-> list of {t, rows (source px), bleed} for the frames with a strip"""
    top = band_top(H)
    ah = int(round((H - top) * AW / W))   # the CROPPED band, at analysis width
    K = max(1, int(round(fps)))          # keep every K-th frame = 1 per second
    cmd = ['ffmpeg', '-v', 'error', '-i', video, '-fps_mode', 'passthrough',
           '-vf', "select='not(mod(n\\,%d))',crop=%d:%d:0:%d,scale=%d:%d"
           % (K, W, H - top, top, AW, ah),
           '-f', 'rawvideo', '-pix_fmt', 'gray', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)

    def read_exact(n):
        buf = b''
        while len(buf) < n:
            chunk = p.stdout.read(n - len(buf))
            if not chunk:
                break
            buf += chunk
        return buf

    out = []
    k = 0
    while True:
        buf = read_exact(AW * ah)
        if len(buf) < AW * ah:
            break
        a = np.frombuffer(buf, dtype=np.uint8).reshape(ah, AW)
        rows = staff_rows(a)
        if rows:
            top_row, bot_row = rows[0], rows[-1]
            band = a[top_row:bot_row + 1]
            bleed = float(((band > 12) & (band < 88)).mean())
            sy = (H - top) / ah              # scaled px -> source px
            # signature of what is written on the staff - two frames with the
            # same signature show the same part of the tab
            sig = (band > 100).sum(axis=0)
            out.append({'t': start + k * K / fps,
                        'rows': [top + int(round(r * sy)) for r in rows],
                        'bleed': bleed, 'sig': sig})
        k += 1
    p.wait()
    return out


def crop(video, t, bbox, out, zoom=1):
    x, y, w, h = bbox
    os.makedirs(os.path.dirname(out), exist_ok=True)
    vf = 'crop=%d:%d:%d:%d' % (w, h, x, y)
    if zoom and zoom != 1:
        vf += ',scale=iw*%d:ih*%d' % (zoom, zoom)
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
                        '-frames:v', '1', '-vf', vf, '-update', '1', out],
                       capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(out):
        raise RuntimeError('crop failed at t=%s: %s' % (t, r.stderr[-300:]))


def even(v):
    return v - (v % 2)


def main():
    vid = sys.argv[1]
    width, maxpan = 1400, 4
    args = sys.argv[2:]
    for i, a in enumerate(args):
        if a == '--width':
            width = int(args[i + 1])
        if a == '--max':
            maxpan = int(args[i + 1])

    video = 'dl/%s.mp4' % vid
    if not os.path.exists(video):
        sys.exit('no video: ' + video)
    fps, start, W, H = probe(video)
    hits = scan(video, fps, start, W, H)

    base = 'frames/det_%s' % vid
    os.makedirs(base + '/panels', exist_ok=True)

    if not hits:
        print('NO STRIP FOUND in %s - this layout has to be measured by hand' % vid)
        return

    # The strip keeps ONE geometry for the whole video, so take the geometry
    # that the most samples agree on - a single odd frame (a fade, a title
    # card) must not decide the bbox.
    from collections import Counter
    common = Counter(tuple(h['rows']) for h in hits).most_common(1)[0][0]
    hits = [h for h in hits if tuple(h['rows']) == common]
    rows = list(common)

    # The strip scrolls: every second shows a different part of the tab.  The
    # panels must show DIFFERENT parts, so pick frames spread across the whole
    # on-screen time and drop any that repeat what a previous panel showed.
    hits.sort(key=lambda h: h['t'])
    first, last = hits[0]['t'], hits[-1]['t']
    targets = [first + (last - first) * i / max(1, maxpan - 1)
               for i in range(maxpan)]

    chosen = []
    for tgt in targets:
        near = [h for h in hits if abs(h['t'] - tgt) <= 4.0]
        if not near:
            continue
        best = min(near, key=lambda h: h['bleed'])
        # a panel that shows the same notes as an earlier one is useless
        if any(np.array_equal(best['sig'], c['sig']) for c in chosen):
            continue
        chosen.append(best)
    chosen.sort(key=lambda h: h['t'])

    panels, notes = [], []
    for i, h in enumerate(chosen):
        r0, r5 = rows[0], rows[-1]
        y = even(r0 - MARGIN)
        hh = even(r5 - r0 + 2 * MARGIN)
        # a 720p source is narrower than the default panel width
        w = even(min(width, W))
        bbox = [0, y, w, hh]
        png = '%s/panels/p%d.png' % (base, i)
        crop(video, h['t'], bbox, png)

        im = Image.open(png)
        # the tuning column is the left edge of the strip - the sheet shows it
        # legibly, the agent reads the note names from there
        panels.append({'label': 'TAB',
                       't': round(h['t'], 2), 'bbox': bbox, 'png': png,
                       'bleed': round(h['bleed'], 4)})
        notes.append('panel %d  t=%.2f  bbox=%s  tuning column = x 0..%d'
                     % (i, h['t'], bbox, int(im.size[0] * 0.09)))

    # one contact sheet: the agent reads this instead of every video frame
    ims = [Image.open(p['png']).convert('RGB') for p in panels]
    if not ims:
        print('NO DISTINCT PANELS in %s - the strip shows the same part '
              'the whole time; measure this video by hand' % vid)
        return
    LAB = 26
    sw = max(i.size[0] for i in ims)
    sheet = Image.new('RGB', (sw, sum(i.size[1] + LAB for i in ims)), (18, 18, 18))
    d = ImageDraw.Draw(sheet)
    fnt = ImageFont.truetype(F_BOLD, 17)
    yy = 0
    for i, (im, p) in enumerate(zip(ims, panels)):
        d.rectangle([0, yy, sw, yy + LAB - 1], fill=(0, 0, 0))
        d.text((6, yy + 5), '#%d  t=%.1fs  %s' % (i, p['t'], p['label']),
               font=fnt, fill=(255, 210, 0))
        sheet.paste(im, (0, yy + LAB))
        yy += im.size[1] + LAB
    sheet.save(base + '/sheet.png')

    json.dump({'id': vid, 'sw': W, 'sh': H, 'panels': panels},
              open(base + '/panels.json', 'w'), indent=1)
    open(base + '/panels.txt', 'w', encoding='utf-8').write('\n'.join(notes))

    print('%s  strip on screen %s..%s  ->  %d panels'
          % (vid, hits[0]['t'], hits[-1]['t'], len(panels)))
    for p in panels:
        print('   t=%-9.2f bbox=%-24s %s' % (p['t'], p['bbox'], p['label']))
    print('sheet: %s/sheet.png' % base)


if __name__ == '__main__':
    main()
