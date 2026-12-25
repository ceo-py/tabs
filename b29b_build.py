"""b29b_build.py - build the Red Hot Chili Peppers cards of namespace b29b from the specs.

    py -3.14 b29b_build.py <ID> [<ID> ...]
"""
import glob
import json
import os
import subprocess
import sys

SPEC_DIR = 'b29b_spec'


def pick_video(vid):
    for c in ('dl/%s.mp4' % vid, 'dl/w4_%s.mp4' % vid, 'dl/gz_%s.mp4' % vid):
        if os.path.exists(c) and os.path.getsize(c) > 1000000:
            return c
    return None


def crop(video, t, bbox, out, zoom=1):
    x, y, w, h = bbox
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    vf = 'crop=%d:%d:%d:%d' % (w, h, x, y)
    if zoom and zoom != 1:
        # upscale the crop so tiny 360p / PiP notation stays readable
        vf += ',scale=iw*%d:ih*%d' % (zoom, zoom)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
           '-frames:v', '1', '-vf', vf, out]
    subprocess.run(cmd, check=True, capture_output=True)


def render(vid, s):
    from b29b_compose import make_card
    video = pick_video(vid)
    if not video:
        print('NO VIDEO for', vid)
        return
    sections = []
    for p in s['panels']:
        out = p['png']
        crop(video, p['t'], p['bbox'], out, p.get('zoom', 1))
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
