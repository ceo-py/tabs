# -*- coding: utf-8 -*-
"""SAW "Don't Cry" - full-timeline scan of the chord-name row.

The video is a scrolling score: the tab page pans horizontally, so every
timestamp shows a different slice.  This extracts the chord-name band at
1 fps and stacks it into contact sheets so the complete chord list can be
read off the frames - nothing is assumed from music knowledge.

    py -3.14 _gnr_saw_chords.py
"""
import os
import subprocess

from PIL import Image

R = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(R, "audit_gnr", "saw", "chords")
SRC = os.path.join(R, "dl", "gnr_vqEagexWIC4.mp4")

# the chord-name ink row measured at 541..580 -> crop y 528..600 (even, even)
BAND = (0, 528, 1920, 600)


def main():
    os.makedirs(OUT, exist_ok=True)
    dur = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout.strip())
    print("duration: %.1f s" % dur)

    strips = []
    t = 0.0
    n = 0
    while t < dur:
        p = os.path.join(OUT, "c%04d.png" % n)
        if not os.path.exists(p):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "%.2f" % t,
                            "-i", SRC, "-frames:v", "1", "-update", "1", p])
        strips.append((t, p))
        t += 2.0
        n += 1
    print("strips: %d" % len(strips))

    # stack 10 strips per sheet, each strip scaled to 960 wide
    per = 10
    for s in range(0, len(strips), per):
        chunk = strips[s:s + per]
        ims = []
        for tt, p in chunk:
            im = Image.open(p).convert("RGB").crop(BAND)
            im = im.resize((960, im.height // 2))
            ims.append((tt, im))
        h = sum(i.height + 14 for _, i in ims)
        sheet = Image.new("RGB", (960, h), (20, 20, 30))
        from PIL import ImageDraw
        d = ImageDraw.Draw(sheet)
        y = 0
        for tt, im in ims:
            d.text((4, y + 2), "t=%.0fs" % tt, fill=(255, 220, 80))
            sheet.paste(im, (0, y + 14))
            y += im.height + 14
        sp = os.path.join(OUT, "chordsheet_%02d.png" % (s // per))
        sheet.save(sp)
        print("  ", sp)


if __name__ == "__main__":
    main()
