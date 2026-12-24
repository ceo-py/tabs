# -*- coding: utf-8 -*-
"""Build the Guns N' Roses candidate list and fetch the view count of every video.

Step 1 (--list):   the Guns N' Roses videos of the corpus that carry a TAB flag
Step 2 (default):  ask yt-dlp for the view counts and write _b28_views.json

    py -3.14 _b28_views.py --list
    py -3.14 _b28_views.py
"""
import csv
import json
import os
import re
import subprocess
import sys

R = os.path.dirname(os.path.abspath(__file__))
ARTIST = re.compile(r"guns\s*n['\u2019]?\s*(?:and|&)?\s*roses|\bgnr\b", re.I)
IDS = os.path.join(R, '_b28_gnr_ids.txt')


def candidates():
    out = []
    seen = set()
    for r in csv.DictReader(open(os.path.join(R, '_channels_all_videos.csv'),
                                 encoding='utf-8')):
        if not ARTIST.search(r['title']):
            continue
        if 'TAB' not in r['flags'].split():
            continue
        m = re.search(r'v=([\w-]{11})', r['url'])
        if not m:
            continue
        vid = m.group(1)
        if vid in seen:
            continue
        seen.add(vid)
        out.append({'id': vid, 'title': r['title'], 'channel': r['channel'],
                    'flags': r['flags'],
                    'url': 'https://www.youtube.com/watch?v=' + vid})
    return out


def main():
    cands = candidates()
    if '--list' in sys.argv:
        with open(IDS, 'w', encoding='utf-8') as f:
            for c in cands:
                f.write(c['url'] + '\n')
        print('%d candidates -> %s' % (len(cands), IDS))
        return

    urls = [l.strip() for l in open(IDS, encoding='utf-8') if l.strip()]
    print('%d urls' % len(urls))
    views = {}
    BATCH = 25
    for i in range(0, len(urls), BATCH):
        chunk = urls[i:i + BATCH]
        cmd = ['yt-dlp', '--skip-download', '--no-warnings', '--ignore-config',
               '--extractor-args', 'youtube:player_client=android_vr',
               '--print', '%(id)s\t%(view_count)s\t%(channel)s\t%(duration)s',
               '--'] + chunk
        p = subprocess.run(cmd, capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        for line in p.stdout.splitlines():
            parts = line.split('\t')
            if len(parts) >= 2 and parts[1].isdigit():
                views[parts[0]] = {'views': int(parts[1]),
                                   'channel': parts[2] if len(parts) > 2 else '',
                                   'duration': parts[3] if len(parts) > 3 else ''}
        print('  %d/%d  (%d with views)' % (min(i + BATCH, len(urls)), len(urls),
                                            len(views)))
        sys.stdout.flush()
        json.dump(views, open(os.path.join(R, '_b28_views.json'), 'w',
                              encoding='utf-8'), ensure_ascii=False, indent=1)

    cands = candidates()
    for c in cands:
        v = views.get(c['id'])
        c['views'] = v['views'] if v else 0
        if v and v['channel']:
            c['meta_channel'] = v['channel']
    json.dump(cands, open(os.path.join(R, '_b28_gnr.json'), 'w',
                          encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n%d candidates, %d with views' % (len(cands), sum(1 for c in cands
                                                            if c['views'])))


if __name__ == '__main__':
    main()
