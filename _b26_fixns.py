# -*- coding: utf-8 -*-
"""Point the b26 namespace helpers at their own namespace.

The generator template still carried the old "ba_/bb_/bc_/bd_" prefixes
(SPEC_DIR and the compose import) and the probe wrote to frames/b<letter>_*.
Everything has to become b26<letter>_*.

    py -3.14 _b26_fixns.py
"""
import os
import re

R = os.path.dirname(os.path.abspath(__file__))


def main():
    for letter in 'abcd':
        old = 'b' + letter
        new = 'b26' + letter

        p = os.path.join(R, '%s_build.py' % new)
        s = open(p, encoding='utf-8').read()
        s = s.replace("SPEC_DIR = '%s_spec'" % old, "SPEC_DIR = '%s_spec'" % new)
        s = s.replace('from %s_compose import' % old, 'from %s_compose import' % new)
        s = s.replace('"""%s_build.py' % old, '"""%s_build.py' % new)
        s = s.replace('py -3.14 %s_build.py' % old, 'py -3.14 %s_build.py' % new)
        s = s.replace('namespace %s' % old, 'namespace %s' % new)
        open(p, 'w', encoding='utf-8').write(s)

        p = os.path.join(R, '%s_probe.py' % new)
        s = open(p, encoding='utf-8').read()
        s = s.replace("N = '%s'" % letter, "N = '26%s'" % letter)
        s = s.replace('frames/%s_' % old, 'frames/%s_' % new)
        s = s.replace('"""%s_probe.py' % old, '"""%s_probe.py' % new)
        s = s.replace('py -3.14 %s_probe.py' % old, 'py -3.14 %s_probe.py' % new)
        open(p, 'w', encoding='utf-8').write(s)

        p = os.path.join(R, '%s_compose.py' % new)
        s = open(p, encoding='utf-8').read()
        s = s.replace('"""%s_compose.py' % old, '"""%s_compose.py' % new)
        s = s.replace('namespace %s' % old, 'namespace %s' % new)
        open(p, 'w', encoding='utf-8').write(s)

        print('%s -> %s' % (old, new))

    # verify
    for letter in 'abcd':
        b = open(os.path.join(R, 'b26%s_build.py' % letter), encoding='utf-8').read()
        pr = open(os.path.join(R, 'b26%s_probe.py' % letter), encoding='utf-8').read()
        print('  build SPEC_DIR=%s import=%s | probe N=%s'
              % (re.search(r"SPEC_DIR = '(\w+)'", b).group(1),
                 re.search(r'from (b26\w+_compose) import', b).group(1),
                 re.search(r"N = '(\w+)'", pr).group(1)))


if __name__ == '__main__':
    main()
