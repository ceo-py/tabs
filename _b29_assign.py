# -*- coding: utf-8 -*-
"""Split the batch 27 manifest into the four agent assignment files.

The manifest order is by views, so the split is round-robin over the four
namespaces - each agent gets 6 or 7 songs.

    py -3.14 _b29_assign.py
"""
import json
import os

R = os.path.dirname(os.path.abspath(__file__))
LETTERS = 'abcd'


def main():
    man = json.load(open(os.path.join(R, '_b29_manifest.json'), encoding='utf-8'))
    buckets = {l: [] for l in LETTERS}
    for i, m in enumerate(man):
        l = LETTERS[i % 4]
        buckets[l].append({
            'song': m['song'],
            'id': m['id'],
            'title': m['title'],
            'channel': m['channel'],
            'views': m['views'],
            'out': m['out'],
            'ns': l,
            'spec': 'b29%s_spec/%s.json' % (l, m['id']),
        })
    for l in LETTERS:
        p = os.path.join(R, '_b29%s.json' % l)
        with open(p, 'w', encoding='utf-8') as fh:
            json.dump(buckets[l], fh, ensure_ascii=False, indent=1)
        print('_b29%s.json: %d songs' % (l, len(buckets[l])))


if __name__ == '__main__':
    main()
