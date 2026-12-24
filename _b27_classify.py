# -*- coding: utf-8 -*-
"""Collect the `diagram` value each b25 (Nirvana top 25) agent recorded in
its spec and write chords_diagram_p27.json (same shape as p24).

    py -3.14 _b25_classify.py
"""
import glob
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
SPEC_DIRS = ['b27a_spec', 'b27b_spec', 'b27c_spec', 'b27d_spec']
OUT = os.path.join(ROOT, 'chords_diagram_p27.json')


def main():
    result = {}
    missing = []
    for d in SPEC_DIRS:
        for f in sorted(glob.glob(os.path.join(ROOT, d, '*.json'))):
            spec = json.load(open(f, encoding='utf-8'))
            out = spec.get('out', '').replace('\\', '/')
            val = spec.get('diagram')
            if not out:
                missing.append((f, 'no out'))
                continue
            if val not in ('LETTERS', 'DIAGRAM', 'NONE'):
                missing.append((os.path.basename(f), 'diagram=%r' % (val,)))
                continue
            result[out] = val

    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=1)

    counts = {}
    for v in result.values():
        counts[v] = counts.get(v, 0) + 1
    print('chords_diagram_p27.json: %d cards  %s' % (len(result), counts))
    for out in sorted(result):
        print('  %-58s %s' % (out, result[out]))
    if missing:
        print('\nSPECS NEEDING ATTENTION:')
        for m in missing:
            print('  ', m)


if __name__ == '__main__':
    main()
