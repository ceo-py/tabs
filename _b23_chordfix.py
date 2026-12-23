# -*- coding: utf-8 -*-
"""Fix chord_extract.py so chord names like A7sus4 / Bb6add9 / Am7add11
survive the parse.

THE BUG
-------
`chord_extract.CHORD_TOKEN` builds a chord name as

    root  [quality]  [number]  [ (paren) ]  [ /slash ]  [*]

so the quality word has to come BEFORE the number.  Real chord names put the
number first:  A7sus4, Bb6add9, Am7add11, C6add9, D7sus4, B7add11, G6sus2,
A7sus2, C#7sus2, F#7sus4, D6add11, D7sus.  Those tokens fell through the
whole regex and were dropped from the chord list of 20 published cards.

THE FIX
-------
The number may now be followed by a quality word as well:
    root  [quality]  [number]  [quality]  [ (paren) ]  [ /slash ]  [*]

The change is deliberately narrow: a token must still START with a root
letter and the whole token must be consumed, so ordinary words in the note
are still rejected exactly as before.

    py -3.14 _b23_chordfix.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import chord_extract as ce  # noqa: E402

QUAL = r'(?:maj|min|m|sus|add|dim|aug)'

# the number may be followed by a quality word
NEW_TOKEN = re.compile(
    r'^(?P<root>[A-G][#b]?)'
    r'(?P<qual1>' + QUAL + r'\d*)?'
    r'(?P<num>[0-9]{1,2})?'
    r'(?P<qual2>' + QUAL + r'\d*)?'
    r'(?:\((?P<paren>[^)]*)\))?'
    r'(?P<slash>/[A-G][#b]?(?:' + QUAL + r')?\d*)?'
    r'\*?$')

BRACKET_CHORD = ce.BRACKET_CHORD


def expand(tok):
    """-> the chord names one token stands for"""
    m = NEW_TOKEN.match(tok)
    if not m or m.end() != len(tok):
        return []
    base = (m.group('root') + (m.group('qual1') or '') + (m.group('num') or '')
            + (m.group('qual2') or ''))
    slash = m.group('slash') or ''
    paren = m.group('paren')
    if paren is None:
        return [base + slash]
    p = paren.strip()
    bm = BRACKET_CHORD.match(p)
    if bm:
        # a second chord of the lesson in brackets
        return [base + slash, p[0].upper() + p[1:]]
    # a position hint ("1".."6") or a quality note ("b5") -> plain chord
    return [base + slash]


def parse_chords(note):
    """the same logic as chord_extract.parse_chords, with the new token"""
    if not note:
        return []
    text = note
    labels = list(re.finditer(r'\bChords?\b[^.:]*:', text, flags=re.I))
    if labels:
        text = text[labels[0].end():]
    text = re.split(r'\bStrumming\b\s*[:=]', text, flags=re.I)[0]
    text = re.split(r'[.;]\s', text)[0]
    text = re.sub(r'\((?:[^)]*\bstrings?\b[^)]*)\)', ' ', text, flags=re.I)
    text = re.sub(r'\((?:[^)]*\btuning\b[^)]*)\)', ' ', text, flags=re.I)
    out = []
    for tok in text.split():
        t = tok.strip(',.;:')
        if ':' in t:
            left, right = t.split(':', 1)
            left, right = left.strip(), right.strip()
            if right and re.match(r'^(?:maj|min|m|sus|add|dim|aug)', right, re.I) \
                    and re.match(r'^[A-G][#b]?$', left):
                t = left + right
            else:
                t = right
        if not t:
            continue
        for name in expand(t):
            m2 = re.match(r'^(.+?)(?:\((\d)\)|([12]))$', name)
            if m2 and re.match(r'^[A-G][#b]?[m]?$', m2.group(1)):
                name = m2.group(1)
            if name not in out:
                out.append(name)
    return out


def harvest_all():
    """every (png basename, note) pair, exactly like chord_extract does"""
    found = {}
    for s in ce.discover_sources():
        for png, note in ce.harvest(s):
            found.setdefault(png, note)
    for folder in ce.discover_spec_dirs():
        for png, note in ce.harvest_json_dir(folder):
            found.setdefault(png, note)
    return found


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'check'
    found = harvest_all()
    catalog = json.load(open(os.path.join(ROOT, 'songs.json'), encoding='utf-8'))
    by_base = {}
    for e in catalog:
        by_base.setdefault(os.path.basename(e['card']), []).append(e['card'])
    classes = {}
    cp = os.path.join(ROOT, 'chords_has_diagram.json')
    if os.path.exists(cp):
        classes = json.load(open(cp, encoding='utf-8'))

    old, new = {}, {}
    for base, note in found.items():
        for path in by_base.get(base, []):
            if classes.get(path) == 'NONE':
                continue
            o = ce.parse_chords(note)
            n = parse_chords(note)
            if o:
                old[path] = o
            if n:
                new[path] = n

    lost = [p for p in old if p not in new]
    lost_chords = []
    for p in old:
        if p in new:
            for c in old[p]:
                if c not in new[p]:
                    lost_chords.append((p, c))
    gained = []
    for p in new:
        for c in new[p]:
            if p not in old or c not in old[p]:
                gained.append((p, c))

    print('cards with chords : old %d  new %d' % (len(old), len(new)))
    print('cards lost        : %d' % len(lost))
    print('chords lost       : %d' % len(lost_chords))
    for p, c in lost_chords[:25]:
        print('   LOST %-52s %s' % (p, c))
    print('chords gained     : %d' % len(gained))
    for p, c in gained[:25]:
        print('   GAIN %-52s %s' % (p, c))

    if mode == 'write':
        out = {}
        for path in sorted(set(old) | set(new)):
            n = new.get(path) or old.get(path)
            if n:
                out[path] = n
        json.dump(out, open(os.path.join(ROOT, 'chords.json'), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('\nchords.json written: %d cards' % len(out))
    else:
        print('\n(check mode, nothing written)')


if __name__ == '__main__':
    main()
