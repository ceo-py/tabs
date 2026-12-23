# -*- coding: utf-8 -*-
"""Collect every Nirvana video in the corpus with its view count.

Scans the yt-dlp metadata dumps (chunk_*.json, gz_meta*.jsonl) and joins
them with _channels_all_videos.csv (channel + flags).  Videos that the dumps
do not cover are listed as "no view count" so the gap is visible.

    py -3.24 _b25_nirvana.py
"""
import json
import os
import re
import sys
from collections import defaultdict

R = os.path.dirname(os.path.abspath(__file__))
META = ['chunk_1.json', 'chunk_2.json', 'chunk_3.json',
        'gz_meta.json'] + ['gz_meta_part_%d.jsonl' % i for i in range(6)]

ARTIST = re.compile(r'\bnirvana\b', re.I)
TABWORD = re.compile(r'\btabs?\b|\bchords?\b|\bfingerstyle\b|\blection\b',
                     re.I)


def scan():
    """-> {video id: {title, channel, views, url}}"""
    out = {}
    for f in META:
        p = os.path.join(R, f)
        if not os.path.exists(p):
            continue
        n = 0
        with open(p, encoding='utf-8') as fh:
            for line in fh:
                line = line.strip()
                if not line or line[0] != '{':
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                title = d.get('title') or ''
                if not ARTIST.search(title):
                    continue
                vid = d.get('id')
                if not vid or vid in out:
                    continue
                out[vid] = {'title': title, 'channel': d.get('channel', ''),
                             'views': d.get('view_count') or 0,
                             'url': 'https://www.youtube.com/watch?v=' + vid}
                n += 1
        print('%-22s %4d nirvana records' % (f, n))
    return out


def csv_rows():
    """-> {video id: (channel, flags)} for every Nirvana video of the corpus"""
    import csv
    out = {}
    for r in csv.DictReader(open(os.path.join(R, '_channels_all_videos.csv'),
                                 encoding='utf-8')):
        if ARTIST.search(r['title']):
            m = re.search(r'v=([\w-]{11})', r['url'])
            if m:
                out[m.group(1)] = (r['channel'], r['flags'])
    return out


def main():
    meta = scan()
    rows = csv_rows()
    print('\ncorpus nirvana videos (csv): %d   with view count: %d'
          % (len(rows), len(meta)))

    merged = {}
    for vid, (chan, flags) in rows.items():
        m = meta.get(vid, {})
        merged[vid] = {'id': vid, 'title': m.get('title', ''),
                       'channel': chan, 'flags': flags,
                       'views': m.get('views', 0),
                       'url': 'https://www.youtube.com/watch?v=' + vid}
    # videos that only the metadata dumps know
    for vid, m in meta.items():
        if vid not in merged:
            merged[vid] = {'id': vid, 'title': m['title'], 'channel': m['channel'],
                           'flags': '', 'views': m['views'], 'url': m['url']}

    json.dump(list(merged.values()), open(os.path.join(R, '_b25_nirvana.json'),
                                          'w', encoding='utf-8'), ensure_ascii=False,
              indent=1)
    with_views = [v for v in merged.values() if v['views']]
    print('total %d   with views %d   without %d'
          % (len(merged), len(with_views), len(merged) - len(with_views)))
    with_views.sort(key=lambda v: -v['views'])
    for v in with_views[:25]:
        print('%9d  %-28s %-42s %s'
              % (v['views'], v['channel'][:28], v['title'][:42], v['id']))


if __name__ == '__main__':
    main()
