# -*- coding: utf-8 -*-
"""Which of the Linkin Park source channels still miss a CHANNEL_URLS entry."""
import os
import re

R = os.path.dirname(os.path.abspath(__file__))

s = open(os.path.join(R, 'site_build.py'), encoding='utf-8').read()
m = re.search(r'CHANNEL_URLS = \{(.*?)\n    \}', s, re.S)
chans = re.findall(r"^\s+'([^']+)':", m.group(1), re.M)

NEED = ['Rock Factory', 'Dotti Brothers', 'Mike Atsushi', 'Steven Perrone',
        'Matt Ten', 'GuitarZero2Hero', 'Eu Toco Punk Assim', 'Yuuki Tsujimura',
        'Rockin Tabs', 'CWZ Guitar', 'DadRock TABS']

for n in NEED:
    print(('OK   ' if n in chans else 'MISS '), n)
print('registered:', len(chans))
