# -*- coding: utf-8 -*-
"""Download the 25 Guns N' Roses source videos into dl/.

yt-dlp only works here with the android_creator client and an explicit
format list; the installed plugin dir is skipped because the site-packages
copy of the bgutil plugin still crashes with "once=True".

    py -3.14 _b28_dlrun.py
"""
import json
import os
import subprocess
import sys

R = os.path.dirname(os.path.abspath(__file__))
DL = os.path.join(R, 'dl')

FMT = '299/137/136/303/399/18/best'


def dl_one(vid):
    out = os.path.join(DL, vid + '.mp4')
    if os.path.exists(out) and os.path.getsize(out) > 200000:
        return 'skip', vid, os.path.getsize(out)
    cmd = [
        sys.executable, '-m', 'yt_dlp',
        '--no-warnings',
        '--no-plugin-dirs',
        '--plugin-dirs', R,
        '--extractor-args', 'youtube:player_client=android_creator',
        '-f', FMT,
        '-o', out,
        'https://www.youtube.com/watch?v=' + vid,
    ]
    p = subprocess.run(cmd, cwd=R, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode == 0 and os.path.exists(out):
        return 'ok', vid, os.path.getsize(out)
    tail = (p.stderr or p.stdout or '').strip().splitlines()[-3:]
    return 'FAIL', vid, ' | '.join(tail)


def main():
    os.makedirs(DL, exist_ok=True)
    man = json.load(open(os.path.join(R, '_b28_manifest.json'), encoding='utf-8'))
    for i, m in enumerate(man, 1):
        st, vid, info = dl_one(m['id'])
        print('%2d/%d %-6s %-22s %s  %s' % (i, len(man), st, m['song'][:22], vid, info),
              flush=True)


if __name__ == '__main__':
    main()
