# -*- coding: utf-8 -*-
"""Fetch the view counts that came back empty with the android_vr client.

    py -3.14 _b29_views2.py
"""
import json
import os
import subprocess
import sys
import time

R = os.path.dirname(os.path.abspath(__file__))


def views(vid, client):
    cmd = [sys.executable, '-m', 'yt_dlp', '--no-warnings', '--no-plugin-dirs',
           '--plugin-dirs', R, '--skip-download',
           '--extractor-args', 'youtube:player_client=' + client,
           '--print', '%(view_count)s', 'https://www.youtube.com/watch?v=' + vid]
    p = subprocess.run(cmd, cwd=R, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    out = (p.stdout or '').strip().splitlines()
    return int(out[-1]) if out and out[-1].strip().isdigit() else 0


def main():
    rows = json.load(open(os.path.join(R, '_b29_views.json'), encoding='utf-8'))
    missing = [r for r in rows if not r.get('views')]
    print('missing view counts: %d' % len(missing), flush=True)
    for i, r in enumerate(missing, 1):
        for client in ('android_creator', 'web_safari,mweb', 'ios'):
            v = views(r['id'], client)
            if v:
                r['views'] = v
                break
            time.sleep(1)
        print('%3d/%d  %-12s %9s  %s' % (i, len(missing), r['id'], r['views'],
                                        r['song'][:40]), flush=True)
        if i % 20 == 0:
            with open(os.path.join(R, '_b29_views.json'), 'w', encoding='utf-8') as fh:
                json.dump(rows, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(R, '_b29_views.json'), 'w', encoding='utf-8') as fh:
        json.dump(rows, fh, ensure_ascii=False, indent=1)
    print('done: %d with views' % sum(1 for r in rows if r.get('views')))


if __name__ == '__main__':
    main()
