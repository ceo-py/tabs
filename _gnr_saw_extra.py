# -*- coding: utf-8 -*-
"""SAW "Don't Cry" - is a STRUMMING PATTERN shown anywhere?

The SAW score page shows chord names above the tab staff.  A strumming
pattern would be a separate printed element (stroke symbols, D-DU-UDU
letters, or a separate diagram).  This script walks the whole timeline and
extracts EVERY band of the frame that is not part of the known score
structure, so any extra element can be judged by eye.

Known structure at 1920x1080:
    0   .. 480   video (sky photo + title overlay)
    482 .. 540   white page, blank
    541 .. 580   CHORD NAMES
    582 .. 657   white page, blank
    658 .. 886   TAB STAFF
    888 .. 961   white page, blank
    962 .. 1079  video (dark strip)

    py -3.14 _gnr_saw_extra.py
"""
import os
import subprocess

from PIL import Image, ImageDraw

R = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(R, "audit_gnr", "saw", "extra")
SRC = os.path.join(R, "dl", "gnr_vqEagexWIC4.mp4")

# bands that are NOT the score - anything printed here is an extra element
BANDS = {
    "top_video": (0, 0, 1920, 482),
    "gap_chord_staff": (0, 582, 1920, 658),
    "below_staff": (0, 888, 1920, 962),
    "bottom_video": (0, 962, 1920, 1080),
}


def frame(t):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "f%06.2f.png" % t)
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "%.2f" % t,
                        "-i", SRC, "-frames:v", "1", "-update", "1", p])
    return Image.open(p).convert("RGB")


def main():
    times = [5, 25, 45, 65, 85, 105, 125, 145, 165, 185, 205, 225]
    for name, (x0, y0, x1, y1) in BANDS.items():
        ims = []
        for t in times:
            im = frame(t).crop((x0, y0, x1, y1))
            sc = 960.0 / im.width
            ims.append((t, im.resize((960, max(1, int(im.height * sc))))))
        h = sum(i.height + 12 for _, i in ims)
        sheet = Image.new("RGB", (960, h), (30, 30, 40))
        d = ImageDraw.Draw(sheet)
        y = 0
        for t, im in ims:
            d.text((4, y + 1), "%s t=%.0fs" % (name, t), fill=(255, 220, 80))
            sheet.paste(im, (0, y + 12))
            y += im.height + 12
        sp = os.path.join(OUT, "band_%s.png" % name)
        sheet.save(sp)
        print("  ", sp)


if __name__ == "__main__":
    main()
