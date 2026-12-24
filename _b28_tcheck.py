# -*- coding: utf-8 -*-
"""Check that every panel PNG in the b28 specs can be reproduced from the
video with the spec's own (t, bbox).

An agent may have picked the frame by eye and then written a different `t`
into the spec.  The build script re-crops from the video, so a wrong `t`
silently replaces a good panel with a different frame at build time.
This script re-crops every panel and reports the mean absolute difference
against the PNG the agent left on disk.

    py -3.14 _b28_tcheck.py [b28a_spec b28b_spec ...]
"""
import glob
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(ROOT, 'frames', '_b28_tcheck.png')


def pick_video(vid):
    for c in ('dl/%s.mp4' % vid, 'dl/w4_%s.mp4' % vid, 'dl/gz_%s.mp4' % vid):
        if os.path.exists(c) and os.path.getsize(c) > 1000000:
            return c
    return None


def crop(video, t, bbox, out, zoom=1):
    x, y, w, h = bbox
    vf = 'crop=%d:%d:%d:%d' % (w, h, x, y)
    if zoom and zoom != 1:
        vf += ',scale=iw*%d:ih*%d' % (zoom, zoom)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i',
                    video, '-frames:v', '1', '-vf', vf, out],
                   check=True, capture_output=True)


def diff(a, b):
    """mean |a-b| over the common area, in 0..255"""
    x, y, w, h = bbox_common(a, b)
    if not w or not h:
        return 255.0
    A = np.asarray(a.convert('L')).astype(np.int32)[y:y + h, x:x + w]
    B = np.asarray(b.convert('L')).astype(np.int32)[y:y + h, x:x + w]
    return float(np.abs(A - B).mean())


def bbox_common(a, b):
    w = min(a.size[0], b.size[0])
    h = min(a.size[1], b.size[1])
    return 0, 0, w, h


def main():
    dirs = sys.argv[1:] or ['b28a_spec', 'b28b_spec', 'b28c_spec', 'b28d_spec']
    total = 0
    bad = 0
    for d in dirs:
        for f in sorted(glob.glob(os.path.join(ROOT, d, '*.json'))):
            spec = json.load(open(f, encoding='utf-8'))
            vid = os.path.splitext(os.path.basename(f))[0]
            video = pick_video(vid)
            if not video:
                print('NO VIDEO %s' % vid)
                continue
            for p in spec.get('panels', []):
                total += 1
                png = os.path.join(ROOT, p['png'])
                if not os.path.exists(png):
                    print('MISSING  %s %s' % (vid, p['png']))
                    bad += 1
                    continue
                crop(video, p['t'], p['bbox'], TMP, p.get('zoom', 1))
                a = Image.open(png).convert('RGB')
                b = Image.open(TMP).convert('RGB')
                dm = diff(a, b)
                if dm > 6.0:
                    bad += 1
                    print('DIFF %-14s %-24s t=%-8s bbox=%-22s diff=%.1f'
                          % (vid, os.path.basename(p['png']), p['t'],
                             p['bbox'], dm))
                else:
                    print('ok   %-14s %-24s t=%-8s diff=%.1f'
                          % (vid, os.path.basename(p['png']), p['t'], dm))
    print('\n%d panels, %d not reproducible' % (total, bad))


if __name__ == '__main__':
    main()
