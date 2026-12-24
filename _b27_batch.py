# -*- coding: utf-8 -*-
"""Build gz_batches/batch25.json (the Linkin Park top 25) from the manifest and
the specs the b25a..b25d agents wrote.

The `tag` is taken from the spec (the agent recorded what the video really
shows), the `out` path and the source channel come from _b27_manifest.json.

    py -3.14 _b25_batch.py
"""
import glob
import json
import os

R = os.path.dirname(os.path.abspath(__file__))
SPEC_DIRS = ['b27a_spec', 'b27b_spec', 'b27c_spec', 'b27d_spec']


def main():
    man = {m['id']: m for m in json.load(open(os.path.join(R, '_b27_manifest.json'),
                                             encoding='utf-8'))}
    specs = {}
    for d in SPEC_DIRS:
        for f in sorted(glob.glob(os.path.join(R, d, '*.json'))):
            s = json.load(open(f, encoding='utf-8'))
            specs[os.path.splitext(os.path.basename(f))[0]] = s

    rows = []
    problems = []
    for vid, m in man.items():
        s = specs.get(vid)
        if not s:
            problems.append('%s  %s  -> no spec' % (vid, m['song']))
            continue
        if s.get('out', '').replace('\\', '/') != m['out']:
            problems.append('%s  out mismatch: spec=%r manifest=%r'
                            % (vid, s.get('out'), m['out']))
            continue
        rows.append({
            'id': vid,
            'artist': 'Linkin Park',
            'song': m['song'],
            'tag': s.get('tag', 'Tabs + Chords'),
            'rock': True,
            'out': m['out'],
            'url': 'https://www.youtube.com/watch?v=' + vid,
            'source_channel': m['channel'],
        })

    rows.sort(key=lambda r: -r['out'].count('x'))
    rows.sort(key=lambda r: r['song'].lower())
    out = os.path.join(R, 'gz_batches', 'batch25.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print('batch25.json: %d rows' % len(rows))
    for r in rows:
        print('  %-24s %-28s %-14s %s' % (r['song'], r['source_channel'], r['tag'], r['id']))
    if problems:
        print('\nPROBLEMS (%d):' % len(problems))
        for p in problems:
            print('  ', p)


if __name__ == '__main__':
    main()
