# -*- coding: utf-8 -*-
"""Derive the b27 pipeline helpers from the b26 ones.

    py -3.14 _b27_mkpipe.py
"""
import os

R = os.path.dirname(os.path.abspath(__file__))

PAIRS = [
    ('_b26_classify.py', '_b27_classify.py'),
    ('_b26_check_all.py', '_b27_check_all.py'),
    ('_b26_batch.py', '_b27_batch.py'),
    ('_b26_verify.py', '_b27_verify.py'),
    ('_b26_fixbbox.py', '_b27_fixbbox.py'),
    ('_b26_retry.py', '_b27_retry.py'),
    ('_b26_chancheck.py', '_b27_chancheck.py'),
    ('_b26_vidcheck.py', '_b27_vidcheck.py'),
    ('_b26_dump.py', '_b27_dump.py'),
]


def main():
    for src, dst in PAIRS:
        s = open(os.path.join(R, src), encoding='utf-8').read()
        for letter in 'abcd':
            s = s.replace('b26%s_spec' % letter, 'b27%s_spec' % letter)
            s = s.replace('b26%s_build.py' % letter, 'b27%s_build.py' % letter)
        s = s.replace('chords_diagram_p26.json', 'chords_diagram_p27.json')
        s = s.replace('batch24.json', 'batch25.json')
        s = s.replace('_b26_manifest.json', '_b27_manifest.json')
        s = s.replace('_b26_check_tmp.png', '_b27_check_tmp.png')
        s = s.replace('_b26_green_day.json', '_b27_linkin_park.json')
        s = s.replace('the b26 wave (the Green Day top 25)',
                      'the b27 wave (the Linkin Park top 25)')
        s = s.replace('the Green Day top 25', 'the Linkin Park top 25')
        s = s.replace('Green Day', 'Linkin Park')
        s = s.replace('b26X', 'b27X')
        open(os.path.join(R, dst), 'w', encoding='utf-8').write(s)
        print('wrote', dst)


if __name__ == '__main__':
    main()
