# -*- coding: utf-8 -*-
"""Create the four b28 namespace helpers (probe / build / compose) for the
Guns N' Roses batch.

The b27 helpers are copied, not re-typed: only the namespace strings change
(b27a -> b28a, frames/b27a_ -> frames/b28a_, b27a_spec -> b28a_spec).

    py -3.14 _b28_mkns.py
"""
import os

R = os.path.dirname(os.path.abspath(__file__))


def main():
    for letter in 'abcd':
        for name in ('probe', 'build', 'compose'):
            src = os.path.join(R, 'b27%s_%s.py' % (letter, name))
            s = open(src, encoding='utf-8').read()
            s = s.replace('b27%s' % letter, 'b28%s' % letter)
            s = s.replace("N = '27%s'" % letter, "N = '28%s'" % letter)
            s = s.replace('Linkin Park', "Guns N' Roses")
            out = os.path.join(R, 'b28%s_%s.py' % (letter, name))
            with open(out, 'w', encoding='utf-8') as f:
                f.write(s)
            print('wrote', os.path.basename(out))


if __name__ == '__main__':
    main()
