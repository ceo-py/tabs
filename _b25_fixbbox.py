# -*- coding: utf-8 -*-
"""Normalise the odd bbox values of the b25 specs.

ffmpeg aligns the crop origin and the crop size down to the chroma grid, so
an odd y or width moves the panel by a pixel and an odd y drags a dark row
into the panel's top edge.  Rounding the bbox down to even numbers makes the
crop reproducible and matches the PNG that is already on disk.

    py -3.14 _b25_fixbbox.py          # rewrite the specs
    py -3.14 _b25_fixbbox.py --build  # ... and re-render the affected cards
"""
import glob
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SPEC_DIRS = ['b25a_spec', 'b25b_spec', 'b25c_spec', 'b25d_spec']
BUILD = {'b25a_spec': 'b25a_build.py', 'b25b_spec': 'b25b_build.py',
         'b25c_spec': 'b25c_build.py', 'b25d_spec': 'b25d_build.py'}


def even(n):
    return n - (n % 2)


def main():
    build = '--build' in sys.argv
    changed = {}
    for d in SPEC_DIRS:
        for f in sorted(glob.glob(os.path.join(ROOT, d, '*.json'))):
            spec = json.load(open(f, encoding='utf-8'))
            hit = False
            for p in spec.get('panels', []):
                x, y, w, h = p['bbox']
                nx, ny, nw, nh = even(x), even(y), even(w), even(h)
                if (nx, ny, nw, nh) != (x, y, w, h):
                    p['bbox'] = [nx, ny, nw, nh]
                    hit = True
                    print('%-18s %-34s %s -> %s' % (os.path.basename(f), p['label'][:34],
                                                    [x, y, w, h], [nx, ny, nw, nh]))
            if hit:
                changed[d] = changed.get(d, []) + [os.path.splitext(os.path.basename(f))[0]]
                with open(f, 'w', encoding='utf-8') as fh:
                    json.dump(spec, fh, ensure_ascii=False, indent=1)

    if not changed:
        print('no odd bbox left')
        return
    if not build:
        print('\nrewrote %d specs - run again with --build to re-render' % len(changed))
        return
    for d, ids in changed.items():
        cmd = [sys.executable, '-m', 'b25_build', *ids] if False else \
              [sys.executable, BUILD[d], *ids]
        print('\n$ %s %s' % (BUILD[d], ' '.join(ids)))
        subprocess.run(cmd, cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
