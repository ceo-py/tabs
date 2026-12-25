# -*- coding: utf-8 -*-
"""Create the four b29 namespace helpers (probe / build / compose) for the
Red Hot Chili Peppers batch.

The b28 helpers are copied, not re-typed: only the namespace strings change
(b28a -> b29a, frames/b28a_ -> frames/b29a_, b28a_spec -> b29a_spec).

    py -3.14 _b29_mkns.py
"""
import os

R = os.path.dirname(os.path.abspath(__file__))


def main():
    for letter in 'abcd':
        for name in ('probe', 'build', 'compose'):
            src = os.path.join(R, 'b28%s_%s.py' % (letter, name))
            s = open(src, encoding='utf-8').read()
            s = s.replace('b28%s' % letter, 'b29%s' % letter)
            s = s.replace("N = '28%s'" % letter, "N = '29%s'" % letter)
            s = s.replace("Guns N' Roses", 'Red Hot Chili Peppers')
            out = os.path.join(R, 'b29%s_%s.py' % (letter, name))
            with open(out, 'w', encoding='utf-8') as f:
                f.write(s)
            print('wrote', os.path.basename(out))


if __name__ == '__main__':
    main()
