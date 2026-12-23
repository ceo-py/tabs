# -*- coding: utf-8 -*-
"""SAW "Don't Cry" - crop the candidate panel regions and stack them so the
chord names of every candidate can be read off before the spec is written.

Panel bbox = [0, 528, 1920, 360] -> y 528..888 covers the chord-name row
(541..580) and the tab staff (658..886).

    py -3.14 _gnr_saw_panels.py
"""
import os
import subprocess

from PIL import Image, ImageDraw

R = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(R, "audit_gnr", "saw", "panels")
SRC = os.path.join(R, "dl", "gnr_vqEagexWIC4.mp4")
BBOX = (0, 528, 1920, 888)

CANDS = [2, 10, 30, 50, 70, 90, 110, 130, 150, 170, 190, 210, 230]


def main():
    os.makedirs(OUT, exist_ok=True)
    ims = []
    for t in CANDS:
        p = os.path.join(OUT, "p%05d.png" % t)
        if not os.path.exists(p):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", SRC,
                            "-frames:v", "1", "-update", "1", p])
        im = Image.open(p).convert("RGB").crop(BBOX)
        ims.append((t, im))
    # 2 columns
    colw = 960
    rows = (len(ims) + 1) // 2
    h = rows * (im.height // 2 + 16)
    sheet = Image.new("RGB", (colw * 2, h), (25, 25, 35))
    d = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(ims):
        r, c = divmod(i, 2)
        y = r * (im.height // 2 + 16)
        d.text((c * colw + 4, y + 2), "t=%ds" % t, fill=(255, 220, 80))
        sheet.paste(im.resize((colw, im.height // 2)), (c * colw, y + 16))
    sp = os.path.join(OUT, "candidates.png")
    sheet.save(sp)
    print(sp)


if __name__ == "__main__":
    main()
