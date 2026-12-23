# -*- coding: utf-8 -*-
"""Measure the SAW "Don't Cry" layout precisely.

The SAW videos show a scrolling tab page: the tab staff sits in a light band
with chord NAMES printed above it.  This script finds the band edges and the
chord-name row for a set of timestamps, so the spec can use even pixel boxes.

    py -3.14 _gnr_saw_layout.py
"""
import os
import subprocess

from PIL import Image

R = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(R, "audit_gnr", "saw")
VID = "vqEagexWIC4"
SRC = os.path.join(R, "dl", "gnr_%s.mp4" % VID)


def frame(t):
    p = os.path.join(OUT, "t%06.2f.png" % t)
    os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "%.2f" % t,
                        "-i", SRC, "-frames:v", "1", "-update", "1", p])
    return Image.open(p).convert("RGB")


def row_profile(im):
    """for every row: how many pixels differ from the page background"""
    w, h = im.size
    px = im.load()
    # a page row is mostly white/cream; a dark row is video
    out = []
    for y in range(h):
        dark = 0
        for x in range(0, w, 8):
            r, g, b = px[x, y]
            if r + g + b < 600:
                dark += 1
        out.append(dark)
    return out


def main():
    for t in (5, 30, 60, 90, 120, 150, 180, 210, 240):
        im = frame(t)
        w, h = im.size
        prof = row_profile(im)
        # rows that are "mostly light" = the score page
        light = [y for y, d in enumerate(prof) if d < 6]
        if not light:
            print("t=%6.2f  no light band" % t)
            continue
        # contiguous runs of light rows
        runs = []
        s = light[0]
        p = light[0]
        for y in light[1:]:
            if y == p + 1:
                p = y
            else:
                runs.append((s, p))
                s = y
                p = y
        runs.append((s, p))
        runs = [r for r in runs if r[1] - r[0] > 20]
        print("t=%6.2f  frame=%dx%d  light runs: %s" % (t, w, h, runs))


if __name__ == "__main__":
    main()
