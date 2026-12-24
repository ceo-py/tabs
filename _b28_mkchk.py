# -*- coding: utf-8 -*-
"""Copy the b27 check scripts to the b28 namespace.

The checkers are the same for every wave - only the namespace strings and the
file names change (b27 -> b28, batch25 -> batch26, chords_diagram_p27 ->
chords_diagram_p28).  Copying them keeps the waves comparable.

    py -3.14 _b28_mkchk.py
"""
import os

R = os.path.dirname(os.path.abspath(__file__))

# source -> (target, [(old, new), ...])
JOBS = {
    '_b27_check_all.py': ('_b28_check_all.py', [('b27', 'b28'), ('Linkin Park', "Guns N' Roses")]),
    '_b27_review.py': ('_b28_review.py', [('b27', 'b28'), ('Linkin Park', "Guns N' Roses")]),
    '_b27_fixbbox.py': ('_b28_fixbbox.py', [('b27', 'b28')]),
    '_b27_verify.py': ('_b28_verify.py', [('b27', 'b28'), ('batch25', 'batch26'),
                                          ('Linkin Park', "Guns N' Roses")]),
    '_b27_tcheck.py': ('_b28_tcheck.py', [('b27', 'b28')]),
}


def main():
    for src, (dst, reps) in JOBS.items():
        s = open(os.path.join(R, src), encoding='utf-8').read()
        for old, new in reps:
            s = s.replace(old, new)
        with open(os.path.join(R, dst), 'w', encoding='utf-8') as f:
            f.write(s)
        print('wrote', dst)


if __name__ == '__main__':
    main()
