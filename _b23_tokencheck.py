# -*- coding: utf-8 -*-
"""Flag chord-like tokens in a note that the parser does not understand.

A token like "AM7" or "C#m7" that starts with a note letter but is not a
known chord name is silently dropped by chord_extract.parse_chords - the
card then shows a chord that never reaches the site's legend.

    py -3.14 _b23_tokencheck.py b22a_spec b23a_spec b23b_spec b23c_spec b23d_spec
"""
import glob
import json
import os
import re
import sys

from chord_extract import expand_token, parse_chords

ROOT = os.path.dirname(os.path.abspath(__file__))

# words that are not chords but may start with a note letter
WORDS = {'a', 'and', 'again', 'all', 'am', 'an', 'at', 'be', 'but', 'by',
         'can', 'do', 'for', 'if', 'in', 'is', 'it', 'let', 'like', 'no',
         'not', 'of', 'on', 'or', 'out', 'so', 'the', 'this', 'to', 'up',
         'we', 'when', 'you'}


def main():
    dirs = sys.argv[1:] or ['b22a_spec', 'b23a_spec', 'b23b_spec', 'b23c_spec',
                            'b23d_spec']
    bad = 0
    for d in dirs:
        for f in sorted(glob.glob(os.path.join(ROOT, d, '*.json'))):
            spec = json.load(open(f, encoding='utf-8'))
            note = spec.get('note', '')
            parsed = {c.lower() for c in parse_chords(note)}
            # only the chord segment of the note
            m = re.search(r'\bChords?\b[^.:]*:(.*?)(\bStrumming\b|$)',
                          note, flags=re.I | re.S)
            seg = m.group(1) if m else note
            for tok in seg.split():
                t = tok.strip(',.;:()')
                if not t or not re.match(r'^[A-G][#b]?', t):
                    continue
                low = t.lower()
                if low in WORDS or re.match(r'^[A-G][#b]?\d*$', t):
                    continue          # plain chord or a word
                if low in parsed:
                    continue
                names = expand_token(t)
                if names and all(n.lower() in parsed for n in names):
                    continue
                print('%-24s %-12s token %-10s -> %s'
                      % (os.path.basename(f)[:-5], spec.get('title', '')[:12],
                         t, names or 'NOT PARSED'))
                bad += 1
    print('\n%d suspicious tokens' % bad)


if __name__ == '__main__':
    main()
