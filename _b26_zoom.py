# -*- coding: utf-8 -*-
"""Add the per-panel `zoom` support to the b26 build scripts.

Some of the Green Day sources are low resolution (360p) or show the notation
in a small overlay; a pure pixel upscale of the crop keeps the TAB readable
without inventing anything.

    py -3.14 _b26_zoom.py
"""
import os

R = os.path.dirname(os.path.abspath(__file__))

OLD_CROP = """def crop(video, t, bbox, out):
    x, y, w, h = bbox
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
           '-frames:v', '1', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), out]
    subprocess.run(cmd, check=True, capture_output=True)"""

NEW_CROP = """def crop(video, t, bbox, out, zoom=1):
    x, y, w, h = bbox
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    vf = 'crop=%d:%d:%d:%d' % (w, h, x, y)
    if zoom and zoom != 1:
        # upscale the crop so tiny 360p / PiP notation stays readable
        vf += ',scale=iw*%d:ih*%d' % (zoom, zoom)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', video,
           '-frames:v', '1', '-vf', vf, out]
    subprocess.run(cmd, check=True, capture_output=True)"""

OLD_CALL = "crop(video, p['t'], p['bbox'], out)"
NEW_CALL = "crop(video, p['t'], p['bbox'], out, p.get('zoom', 1))"


def main():
    for letter in 'abcd':
        p = os.path.join(R, 'b26%s_build.py' % letter)
        s = open(p, encoding='utf-8').read()
        if OLD_CROP in s:
            s = s.replace(OLD_CROP, NEW_CROP)
        if OLD_CALL in s:
            s = s.replace(OLD_CALL, NEW_CALL)
        open(p, 'w', encoding='utf-8').write(s)
        print('patched', os.path.basename(p))


if __name__ == '__main__':
    main()
