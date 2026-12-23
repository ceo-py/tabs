# -*- coding: utf-8 -*-
"""SAW "Don't Cry" - the opening: tempo, key, section titles, clef.

    py -3.14 _gnr_saw_head.py
"""
import os
import subprocess

from PIL import Image, ImageDraw

R = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(R, "audit_gnr", "saw", "head")
SRC = os.path.join(R, "dl", "gnr_vqEagexWIC4.mp4")


def main():
    os.makedirs(OUT, exist_ok=True)
    ims = []
    for t in (0, 1.5, 3, 4.5, 6, 8, 10, 12):
        p = os.path.join(OUT, "h%05.1f.png" % t)
        if not os.path.exists(p):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "%.2f" % t,
                            "-i", SRC, "-frames:v", "1", "-update", "1", p])
        im = Image.open(p).convert("RGB")
        ims.append((t, im))
    # full frame, scaled
    sheet = Image.new("RGB", (960, 540 * 4), (20, 20, 30))
    d = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(ims[:4]):
        sheet.paste(im.resize((960, 540)), (0, i * 540))
        d.text((6, i * 540 + 6), "t=%.1fs" % t, fill=(255, 220, 80))
    sheet.crop((0, 0, 960, 2160)).save(os.path.join(OUT, "head_A.png"))
    sheet2 = Image.new("RGB", (960, 540 * 4), (20, 20, 30))
    d2 = ImageDraw.Draw(sheet2)
    for i, (t, im) in enumerate(ims[4:]):
        sheet2.paste(im.resize((960, 540)), (0, i * 540))
        d2.text((6, i * 540 + 6), "t=%.1fs" % t, fill=(255, 220, 80))
    sheet2.crop((0, 0, 960, 2160)).save(os.path.join(OUT, "head_B.png"))
    print("head_A.png / head_B.png written")

    # a full-resolution crop of the very first score area (left edge = clef+tempo)
    p = os.path.join(OUT, "h000.0.png")
    im = Image.open(p).convert("RGB")
    im.crop((0, 520, 960, 900)).save(os.path.join(OUT, "clef_tempo.png"))
    print("clef_tempo.png written")


if __name__ == "__main__":
    main()
