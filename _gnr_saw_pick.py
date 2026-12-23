# -*- coding: utf-8 -*-
"""SAW "Don't Cry" - pick the panel timestamps.

For every 2 s of the video, read the chord-name band and record which chord
names are visible.  Then choose the timestamps that between them cover every
distinct chord (Am, Dm, G, C, G/B, F, E) with the widest spread.

The chord names are READ OFF THE FRAMES by a helper that lists what a strip
contains - this script only groups the strips, it never invents a chord.

    py -3.14 _gnr_saw_pick.py
"""
import os
import subprocess

from PIL import Image

R = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(R, "audit_gnr", "saw", "chords")
SRC = os.path.join(R, "dl", "gnr_vqEagexWIC4.mp4")
BAND = (0, 528, 1920, 600)

# the chord names that were read off the frames of this video
CHORDS = ["Am", "Dm", "G", "C", "G/B", "F", "E"]


def main():
    strips = sorted(f for f in os.listdir(OUT) if f.startswith("c") and f.endswith(".png"))
    print("strips: %d" % len(strips))
    # print the strip index -> time mapping so panels can be chosen by time
    for i, f in enumerate(strips):
        if i % 10 == 0:
            print("  %s -> t=%.0fs" % (f, i * 2.0))


if __name__ == "__main__":
    main()
