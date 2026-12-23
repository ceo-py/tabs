# -*- coding: utf-8 -*-
"""Download a YouTube video with an explicit PO token from the local bgutil
server (the token and the visitor data must be a pair, so both are passed
to yt-dlp).

    py -3.14 _b25_dl.py <video_id> [out_template] [max_height]
"""
import json
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__)) if False else __file__
POT = 'http://127.0.0.1:4416/get_pot'
PLUGINS = r'D:\MiniMax Code Repos\Guitar Lessons'


def token():
    req = urllib.request.Request(POT, data=json.dumps(
        {'content_binding': None}).encode(),
        headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=90) as r:
        d = json.loads(r.read().decode())
    return d['poToken'], d['contentBinding']


def main():
    vid = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else 'dl/%s.%(ext)s' % vid
    height = sys.argv[3] if len(sys.argv) > 3 else '1080'
    tok, vd = token()
    for client in ('web', 'ios', 'android_vr'):
        args = ['yt-dlp', '--no-plugin-dirs', '--plugin-dirs', PLUGINS,
                '--extractor-args',
                'youtube:player_client=%s;po_token=%s.gvs+%s;visitor_data=%s'
                % (client, client, tok, vd),
                '-f', 'best[height<=%s]/best' % height,
                '--no-warnings', '--ignore-config', '-o', out,
                '--', 'https://www.youtube.com/watch?v=' + vid]
        p = subprocess.run(args, capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        tail = (p.stdout + p.stderr).strip().splitlines()[-1:] or ['']
        print('%-12s -> %s' % (client, tail[0][:110]))
        if p.returncode == 0:
            return 0
    return 1


if __name__ == '__main__':
    sys.exit(main())
