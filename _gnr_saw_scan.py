# -*- coding: utf-8 -*-
"""SAW "Don't Cry" - precise geometry + full-timeline chord-name scan.

Measures where the chord-name text and the tab staff really are (ink rows),
then walks the whole video at 1 fps and crops the chord-name band so every
chord that appears on screen can be read off the frames.

    py -3.14 _gnr_saw_scan.py
"""
import os
import subprocess

from PIL import Image

R = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(R, "audit_gnr", "saw")
SRC = os.path.join(R, "dl", "gnr_vqEagexWIC4.mp4")


def frame(t):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "scan_%06.2f.png" % t)
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "%.2f" % t,
                        "-i", SRC, "-frames:v", "1", "-update", "1", p])
    return Image.open(p).convert("RGB")


def ink_rows(im, y0, y1, x0=0, x1=1920):
    """rows that carry black ink (text or notation)"""
    px = im.load()
    rows = []
    for y in range(y0, y1):
        n = 0
        for x in range(x0, x1, 4):
            r, g, b = px[x, y]
            if r + g + b < 400:
                n += 1
        rows.append((y, n))
    return rows


def main():
    im = frame(90)
    print("frame", im.size)
    rows = ink_rows(im, 480, 980)
    runs = []
    cur = None
    for y, n in rows:
        if n > 0:
            if cur is None:
                cur = [y, y, n]
            else:
                cur[1] = y
                cur[2] = max(cur[2], n)
        else:
            if cur:
                runs.append(tuple(cur))
                cur = None
    if cur:
        runs.append(tuple(cur))
    print("\nink row runs (y0, y1, max_ink):")
    for r in runs:
        print("   ", r)


if __name__ == "__main__":
    main()
