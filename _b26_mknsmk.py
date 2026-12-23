# -*- coding: utf-8 -*-
"""Create the four b26 namespace helpers (probe / build / compose) for the
Green Day batch.

    py -3.14 _b26_mkns.py
"""
import os
import re

R = os.path.dirname(os.path.abspath(__file__))


def main():
    src = open(os.path.join(R, '_b25_mkns.py'), encoding='utf-8').read()
    # the templates carry the namespace letter in {N} and the file prefix in
    # 'b25%s_%s.py' -> both have to move to b26
    src = src.replace("'b25%s_%s.py' % (n, name)", "'b26%s_%s.py' % (n, name)")
    src = src.replace("Nirvana batch", "Green Day batch")
    src = src.replace("b25X", "b26X")
    src = src.replace("b25a", "b26a").replace("b25b", "b26b")
    src = src.replace("b25c", "b26c").replace("b25d", "b26d")
    out = os.path.join(R, '_b26_mkns.py')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(src)
    print('wrote', os.path.basename(out))


if __name__ == '__main__':
    main()
