# -*- coding: utf-8 -*-
"""View counts for every Red Hot Chili Peppers candidate (batch 27).

    py -3.14 _b29_views.py
"""
import json
import os
import subprocess
import sys

R = os.path.dirname(os.path.abspath(__file__))


def views(vid):
    cmd = [sys.executable, '-m', 'yt_dlp', '--no-warnings', '--no-plugin-dirs',
           '--plugin-dirs', R, '--skip-download',
           '--extractor-args', 'youtube:player_client=android_vr',
           '--print', '%(view_count)s', 'https://www.youtube.com/watch?v=' + vid]
    p = subprocess.run(cmd, cwd=R, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    out = (p.stdout or '').strip().splitlines()
    return int(out[-1]) if out and out[-1].strip().isdigit() else 0


def main():
    rows = json.load(open(os.path.join(R, '_b29_rhcp.json'), encoding='utf-8'))
    out = []
    for i, r in enumerate(rows, 1):
        v = views(r['id'])
        r['views'] = v
        out.append(r)
        print('%3d/%d  %-12s %-9s %s' % (i, len(rows), r['id'], v, r['song'][:44]),
              flush=True)
        if i % 20 == 0:
            with open(os.path.join(R, '_b29_views.json'), 'w', encoding='utf-8') as fh:
                json.dump(out, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(R, '_b29_views.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print('done: %d videos' % len(out))


if __name__ == '__main__':
    main()
