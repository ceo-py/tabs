# -*- coding: utf-8 -*-
"""Every Guns N' Roses video in the corpus (any song) + the "guitar cover with
tabs & chords" channel inventory, to hunt for a chord-name (LETTERS) source.

    py -3.14 _gnr_all.py
"""
import csv
import re

rows = list(csv.DictReader(open("_channels_all_videos.csv", encoding="utf-8")))

ART = re.compile(r"guns\s*n'?[\s.]*roses|\bgnr\b", re.I)

print("=== Guns N' Roses videos in ALL channels ===")
n = 0
for x in rows:
    if ART.search(x["title"]):
        n += 1
        print("  %-30s | %-95s | %s" % (x["channel"][:30], x["title"][:95], x["url"]))
print("total:", n)

print()
print("=== 'guitar cover with tabs & chords' channel: song inventory ===")
ch = [x for x in rows if x["channel"] == "guitar cover with tabs & chords"]
print("videos:", len(ch))
for x in ch:
    print("  %s" % x["title"][:100])
