# -*- coding: utf-8 -*-
"""Derive the b26 pipeline helpers from the b25 ones.

    py -3.14 _b26_mkpipe.py
"""
import os
import re

R = os.path.dirname(os.path.abspath(__file__))

PAIRS = [
    ('_b25_classify.py', '_b26_classify.py'),
    ('_b25_check_all.py', '_b26_check_all.py'),
    ('_b25_batch.py', '_b26_batch.py'),
    ('_b25_verify.py', '_b26_verify.py'),
    ('_b25_fixbbox.py', '_b26_fixbbox.py'),
    ('_b25_retry.py', '_b26_retry.py'),
]


def main():
    for src, dst in PAIRS:
        s = open(os.path.join(R, src), encoding='utf-8').read()
        s = s.replace('b25a_spec', 'b26a_spec').replace('b25b_spec', 'b26b_spec')
        s = s.replace('b25c_spec', 'b26c_spec').replace('b25d_spec', 'b26d_spec')
        s = s.replace('b25%s_build.py', 'b26%s_build.py')
        s = s.replace('chords_diagram_p25.json', 'chords_diagram_p26.json')
        s = s.replace('batch23.json', 'batch24.json')
        s = s.replace('_b25_manifest.json', '_b26_manifest.json')
        s = s.replace('_b25_check_tmp.png', '_b26_check_tmp.png')
        s = s.replace('the b25 wave (the Nirvana top 25)', 'the b26 wave (the Green Day top 25)')
        s = s.replace('the Nirvana top 25', 'the Green Day top 25')
        s = s.replace('b25X', 'b26X')
        s = s.replace('chords_diagram_p24.json', 'chords_diagram_p26.json')
        s = s.replace("'b25_build'", "'b26_build'")
        open(os.path.join(R, dst), 'w', encoding='utf-8').write(s)
        print('wrote', dst)


if __name__ == '__main__':
    main()
