# -*- coding: utf-8 -*-
"""Retry the Nirvana downloads that failed with HTTP 403.

The android_creator client sometimes answers 403 for a single format; the
retry walks down the format list and falls back to another player client.

    py -3.14 _b25_retry.py
"""
import json
import os
import subprocess
import sys
import time

R = os.path.dirname(os.path.abspath(__file__))
DL = os.path.join(R, 'dl')

# (extra args, format list)
STRATEGIES = [
    (['--extractor-args', 'youtube:player_client=android_creator'], '299/137/136/303/399/18/best'),
    (['--extractor-args', 'youtube:player_client=android_creator'], '137/136/18'),
    (['--extractor-args', 'youtube:player_client=android_vr'], '137/136/18/best'),
    (['--extractor-args', 'youtube:player_client=web_safari,mweb'], '137/136/18/best'),
    (['--extractor-args', 'youtube:player_client=android_creator'], '22'),
]


def have(vid):
    p = os.path.join(DL, vid + '.mp4')
    return os.path.exists(p) and os.path.getsize(p) > 200000


def try_one(vid):
    for extra, fmt in STRATEGIES:
        out = os.path.join(DL, vid + '.mp4')
        cmd = [sys.executable, '-m', 'yt_dlp', '--no-warnings',
               '--no-plugin-dirs', '--plugin-dirs', R] + extra + \
              ['-f', fmt, '-o', out, 'https://www.youtube.com/watch?v=' + vid]
        p = subprocess.run(cmd, cwd=R, capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        if have(vid):
            return 'ok', fmt, os.path.getsize(out)
        msg = (p.stderr or p.stdout or '').strip().splitlines()
        msg = msg[-1] if msg else ''
        time.sleep(3)
    return 'FAIL', '', 'all strategies failed'


def main():
    man = json.load(open(os.path.join(R, '_b27_manifest.json'), encoding='utf-8'))
    missing = [m for m in man if not have(m['id'])]
    print('missing %d of %d' % (len(missing), len(man)))
    for m in missing:
        st, fmt, info = try_one(m['id'])
        print('%-6s %-22s %-12s %s %s' % (st, m['song'][:22], m['id'], fmt, info), flush=True)


if __name__ == '__main__':
    main()
