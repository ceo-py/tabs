# -*- coding: utf-8 -*-
"""Download the Guns N' Roses "Don't Cry" candidates into dl/gnr_<ID>.mp4."""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

R = os.path.dirname(os.path.abspath(__file__))
DL = os.path.join(R, "dl")
BASE = "https://www.youtube.com/watch?v="

# the promising ones: tab / lesson / cover with notation in the title
IDS = [
    "eaLPAkNgpJE",  # Mr. Tabs (real)        - Don't Cry - Guitar Tab | Lesson | Cover
    "sCltrQ_-XyM",  # De Gaspari Guitar      - Guitar Cover Tab | Guitar Solo Lesson
    "YPmFMDuLY9I",  # De Gaspari Guitar      - Guitar Solo Lesson | Guitar Cover Tab
    "tFXfLY2_OfU",  # Dotti Brothers         - cover | LESSON | GUITAR TAB
    "wYl4X26XfEk",  # Felipe Quintero Músic  - Guitar Pro 7 TAB
    "9d4U2dr4snE",  # Soumyajit Bhattacharya  - Guitar Instrumental Lesson With Guitar Tab
    "x4PtZ40mZwM",  # Yoni Schlesinger        - Acoustic Cover (+ Tutorial & Tabs)
    "vqEagexWIC4",  # SAW                    - Super Easy Fingerstyle Guitar TAB
    "m9zuBvkoLXE",  # Nikola Gugoski         - Don't cry solo (slow + Play Along Tab)
]


def fetch(vid):
    target = os.path.join(DL, "gnr_%s.mp4" % vid)
    if os.path.exists(target) and os.path.getsize(target) > 100000:
        return vid, "skip"
    for attempt in range(3):
        cmd = [sys.executable, "-m", "yt_dlp", "--no-warnings",
               "--extractor-args", "youtube:player_client=android_creator",
               "-f", "299/137/136/303/399/18/best", "-o", target, BASE + vid]
        subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
        if os.path.exists(target) and os.path.getsize(target) > 100000:
            return vid, "ok"
        time.sleep(10 + attempt * 8)
    return vid, "FAIL"


def main():
    print("%d videos to fetch" % len(IDS), flush=True)
    ok = fail = skip = 0
    with ThreadPoolExecutor(max_workers=3) as ex:
        for vid, st in ex.map(fetch, IDS):
            print("%-6s %s" % (st, vid), flush=True)
            ok += st == "ok"
            skip += st == "skip"
            fail += st == "FAIL"
    print("DONE ok=%d skip=%d fail=%d" % (ok, skip, fail), flush=True)


if __name__ == "__main__":
    main()
