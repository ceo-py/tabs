import json, glob, os
import numpy as np
from PIL import Image

for f in sorted(glob.glob('b27c_spec/*.json')):
    s = json.load(open(f, encoding='utf-8'))
    p = s['out']
    im = Image.open(p).convert('RGB')
    a = np.asarray(im).astype(int)
    bg = a[0, 0]
    ink = (np.abs(a - bg).max(axis=2) > 40)
    rows = ink.any(axis=1)
    last_ink = int(np.max(np.nonzero(rows)[0]))
    # footer channel must sit in the bottom band, right aligned
    band = ink[int(im.size[1] * 0.90):, :]
    right = band[:, int(im.size[1] * 0.0) + int(band.shape[1] * 0.70):]
    print('%-46s %sx%s  last_ink_row=%d (of %d)  footer_right_ink=%5.1f%%'
          % (os.path.basename(p), im.size[0], im.size[1], last_ink, im.size[1],
             100.0 * right.mean()))
print()
print('tofu glyph in any note/label/title text:',
      any(ch in json.load(open(f, encoding="utf-8"))["note"] for f in glob.glob("b27c_spec/*.json")
          for ch in "\u25a1\u25a0\u266a\u2669"))
