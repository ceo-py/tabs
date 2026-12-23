# -*- coding: utf-8 -*-
"""Probe every downloaded Guns N' Roses "Don't Cry" video for on-screen notation.

For each video: report resolution, duration, and a frame sample sheet so the
layout (TAB strip / chord names / fretboard diagram / nothing) can be judged
from the frames alone.

    py -3.14 _gnr_probe.py    -> audit_gnr/*.png  +  _gnr_probe.md
"""
import json
import os
import subprocess

R = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(R, "audit_gnr")

META = {
    "eaLPAkNgpJE": "Mr. Tabs (real) - Don't Cry - Guitar Tab | Lesson | Cover | Tutorial",
    "sCltrQ_-XyM": "De Gaspari Guitar - Don't Cry | Guitar Cover Tab | Guitar Solo Lesson",
    "YPmFMDuLY9I": "De Gaspari Guitar - Don't Cry | Guitar Solo Lesson | Guitar Cover Tab",
    "tFXfLY2_OfU": "Dotti Brothers - cover | LESSON | GUITAR TAB",
    "wYl4X26XfEk": "Felipe Quintero Musica - Guns n roses - Dont cry Guitar Pro 7 TAB",
    "9d4U2dr4snE": "Soumyajit Bhattacharya - Don't Cry Guitar Instrumental Lesson With Guitar Tab",
    "x4PtZ40mZwM": "Yoni Schlesinger - Don't Cry - Acoustic Cover (+ Tutorial & Tabs)",
    "vqEagexWIC4": "SAW - Don't Cry - Super Easy Fingerstyle Guitar TAB",
    "m9zuBvkoLXE": "Nikola Gugoski - Don't cry solo (slow + Play Along Tab)",
}


def probe(vid):
    src = os.path.join(R, "dl", "gnr_%s.mp4" % vid)
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate",
         "-show_entries", "format=duration",
         "-of", "json", src],
        capture_output=True, text=True).stdout
    info = json.loads(out)
    st = info["streams"][0]
    dur = float(info["format"]["duration"])
    return int(st["width"]), int(st["height"]), dur


def sheet(vid, t, dur):
    """a 4x2 contact sheet of frames at t, t+d/8, ..."""
    d = os.path.join(OUT, vid)
    os.makedirs(d, exist_ok=True)
    n = 8
    frames = []
    for i in range(n):
        tt = t + (dur - t) * i / float(n)
        if tt >= dur:
            break
        p = os.path.join(d, "f%02d.png" % i)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "%.2f" % tt,
                        "-i", os.path.join(R, "dl", "gnr_%s.mp4" % vid),
                        "-frames:v", "1", "-update", "1", p])
        frames.append(p)
    if not frames:
        return None
    # stack them vertically with PIL
    from PIL import Image
    ims = [Image.open(p).convert("RGB") for p in frames]
    w = min(i.width for i in ims)
    scale = 480 / float(w)
    ims = [i.resize((int(i.width * scale), int(i.height * scale))) for i in ims]
    h = sum(i.height for i in ims)
    sheetimg = Image.new("RGB", (480, h), (0, 0, 0))
    y = 0
    for i in ims:
        sheetimg.paste(i, (0, y))
        y += i.height
    sp = os.path.join(OUT, "sheet_%s.png" % vid)
    sheetimg.save(sp)
    return sp


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for vid, title in META.items():
        src = os.path.join(R, "dl", "gnr_%s.mp4" % vid)
        if not os.path.exists(src):
            print("MISSING", vid)
            continue
        w, h, dur = probe(vid)
        sp = sheet(vid, min(dur * 0.05, 5.0), dur)
        print("%-12s %dx%d  %6.1fs  %s" % (vid, w, h, dur, sp))
        rows.append({"id": vid, "title": title, "w": w, "h": h,
                     "duration": dur, "sheet": sp})
    json.dump(rows, open(os.path.join(R, "_gnr_probe.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
