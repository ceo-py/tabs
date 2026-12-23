# -*- coding: utf-8 -*-
"""Group the remaining lessons by performer.

Reads REMAINING-LESSONS.md (the GZ2H queue) and _oasis_gap.md (the songs of
other channels that still have no card) and writes REMAINING-BY-ARTIST.md -
the work list for the "one card set per performer" plan.

    py -3.14 _b24_byartist.py
"""
import os
import re
import unicodedata
from collections import Counter, OrderedDict

R = os.path.dirname(os.path.abspath(__file__))


def nfc(s):
    # the channel list holds the same artist twice in two Unicode forms
    # ("Maneskin" with a combining ring) - one performer, one group
    return unicodedata.normalize('NFC', s)


def gz2h_rows():
    out = []
    for line in open(os.path.join(R, 'REMAINING-LESSONS.md'), encoding='utf-8'):
        if not line.startswith('| '):
            continue
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(c) >= 6 and c[0].isdigit():
            out.append({'artist': c[1], 'song': c[2], 'id': c[4].strip('`')})
    return out


def oasis_rows():
    """the songs of the other channels that still have no card (_oasis_gap.md)"""
    path = os.path.join(R, '_oasis_gap.md')
    rows = []
    if not os.path.exists(path):
        return rows
    for line in open(path, encoding='utf-8'):
        if not line.startswith('| '):
            continue
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(c) < 6 or not c[0].isdigit():
            continue
        try:
            rows.append({'song': c[1], 'videos': int(c[2]), 'tab': int(c[3]),
                         'channels': c[4], 'card': c[5]})
        except ValueError:
            continue
    return rows


def main():
    data = gz2h_rows()
    by_artist = OrderedDict()
    for r in data:
        r['artist'] = nfc(r['artist'])
        by_artist.setdefault(r['artist'], []).append(r)

    lines = ['# Останали уроци — по изпълнител', '',
             'Генерирано с `py -3.14 _b24_byartist.py` от `REMAINING-LESSONS.md`.',
             'Планът е да се прави по изпълнител: един изпълнител = един кръг карти.', '',
             '| # | изпълнител | уроци | песни |', '|---|---|---|---|']
    for i, (a, items) in enumerate(by_artist.items(), 1):
        songs = ', '.join('%s (%s)' % (x['song'], x['id']) for x in items)
        lines.append('| %d | %s | %d | %s |' % (i, a, len(items), songs))
    lines.append('')
    lines.append('**общо: %d изпълнителя, %d урока**'
                 % (len(by_artist), len(data)))

    oasis = oasis_rows()
    with_tabs = [r for r in oasis if r['tab']]
    if with_tabs:
        lines += ['', '---', '', '## Други канали — песни без карта', '',
                  '| песня | видеа в корпуса | с tab | канали |', '|---|---|---|---|']
        for r in sorted(with_tabs, key=lambda x: -x['tab']):
            lines.append('| %s | %d | %d | %s |'
                         % (r['song'], r['videos'], r['tab'], r['channels']))
        lines += ['', '**общо: %d песни с %d tab видеа**'
                  % (len(with_tabs), sum(r['tab'] for r in with_tabs))]

    out = os.path.join(R, 'REMAINING-BY-ARTIST.md')
    open(out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('%d performers / %d lessons -> %s'
          % (len(by_artist), len(data), out))
    for i, (a, items) in enumerate(by_artist.items(), 1):
        print('%3d. %-46s %d' % (i, a[:46], len(items)))


if __name__ == '__main__':
    main()
