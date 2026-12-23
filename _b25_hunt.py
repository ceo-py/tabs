# -*- coding: utf-8 -*-
"""Hunt for a downloadable format of one video that only exposes 360p.

    py -3.14 _b25_hunt.py <ID>
"""
import os
import subprocess
import sys

R = os.path.dirname(os.path.abspath(__file__))
DL = os.path.join(R, 'dl')

COMBOS = [
    ('android_creator', '137/136/134/18'),
    ('android_creator', '134'),
    ('android_vr', '18'),
    ('web_creator', '18'),
    ('web_embedded', '18'),
    ('web_safari', '18'),
    ('mweb', '18'),
    ('android', '18'),
    ('android_creator,mweb', '18'),
    ('tv_simply', '18'),
    ('ios', '18'),
    ('android_creator', '233/234/269/230/160'),
    ('web_safari', '233/234/269/230/160'),
    ('mweb', '233/234/269/230/160'),
]


def main():
    vid = sys.argv[1]
    out = os.path.join(DL, vid + '.mp4')
    for client, fmt in COMBOS:
        cmd = [sys.executable, '-m', 'yt_dlp', '--no-warnings',
               '--no-plugin-dirs', '--plugin-dirs', R,
               '--extractor-args', 'youtube:player_client=' + client,
               '-f', fmt, '-o', out,
               'https://www.youtube.com/watch?v=' + vid]
        p = subprocess.run(cmd, cwd=R, capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        ok = os.path.exists(out) and os.path.getsize(out) > 200000
        msg = (p.stderr or p.stdout or '').strip().splitlines()
        print('%-6s %-24s %-22s %s' % ('OK' if ok else 'fail', client, fmt,
                                       msg[-1][:90] if msg else ''), flush=True)
        if ok:
            print('DONE %s %d bytes' % (out, os.path.getsize(out)))
            return
    print('GAVE UP')


if __name__ == '__main__':
    main()
