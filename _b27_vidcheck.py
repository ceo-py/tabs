# -*- coding: utf-8 -*-
"""Check the Linkin Park source videos: present, size and resolution."""
import json
import os
import subprocess

R = os.path.dirname(os.path.abspath(__file__))
man = json.load(open(os.path.join(R, '_b27_manifest.json'), encoding='utf-8'))

missing = []
for m in man:
    p = os.path.join(R, 'dl', m['id'] + '.mp4')
    if not (os.path.exists(p) and os.path.getsize(p) > 200000):
        missing.append(m['song'])
        continue
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                          '-show_entries', 'stream=width,height',
                          '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip()
    print('%-24s %-24s %-10s %s' % (m['song'][:24], m['channel'][:24], out, m['id']))
print('\n%d/%d present' % (len(man) - len(missing), len(man)))
if missing:
    print('MISSING:', missing)
