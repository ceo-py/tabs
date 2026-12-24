# -*- coding: utf-8 -*-
"""Create the four b27 namespace helpers (probe / build / compose) for the
Linkin Park batch.

The b26 helpers are copied, not re-typed: only the namespace strings change
(b26a -> b27a, frames/b26a_ -> frames/b27a_, b26a_spec -> b27a_spec). The
per-panel `zoom` support of b26a_build.py comes along with the copy.

    py -3.14 _b27_mkns.py
"""
import os

R = os.path.dirname(os.path.abspath(__file__))


def main():
    for letter in 'abcd':
        for name in ('probe', 'build', 'compose'):
            src = os.path.join(R, 'b26%s_%s.py' % (letter, name))
            s = open(src, encoding='utf-8').read()
            s = s.replace('b26%s' % letter, 'b27%s' % letter)
            s = s.replace("N = '26%s'" % letter, "N = '27%s'" % letter)
            s = s.replace('Nirvana', 'Linkin Park')
            s = s.replace('Green Day batch', 'Linkin Park batch')
            out = os.path.join(R, 'b27%s_%s.py' % (letter, name))
            with open(out, 'w', encoding='utf-8') as f:
                f.write(s)
            print('wrote', os.path.basename(out))


if __name__ == '__main__':
    main()
