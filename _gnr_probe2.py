# -*- coding: utf-8 -*-
"""Build contact sheets for the 4 extra Guns N' Roses "Don't Cry" candidates."""
import json
import os
import subprocess

from PIL import Image

R = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(R, "audit_gnr")

NEW = {
    "JEhPMywtGGU": "Dotti Brothers - How to Play Don't Cry - Guns N' Roses",
    "yOy_LdECpEs": "Matt Ten - Don't Cry SOLO (Guns 'N Roses)",
    "0vTF0S0XZyQ": "christianvib - Don't Cry Solo | Guns 'N Roses",
    "NWohqf_nUsA": "Martijn Deuling - Guitar Solo Tutorial Don't Cry",
}


def main():
    for vid, title in NEW.items():
        src = os.path.join(R, "dl", "gnr_%s.mp4" % vid)
        info = json.loads(subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height",
             "-show_entries", "format=duration", "-of", "json", src],
            capture_output=True, text=True).stdout)
        w = int(info["streams"][0]["width"])
        h = int(info["streams"][0]["height"])
        dur = float(info["format"]["duration"])
        d = os.path.join(OUT, vid)
        os.makedirs(d, exist_ok=True)
        frames = []
        for i in range(8):
            tt = dur * 0.05 + (dur * 0.9) * i / 8.0
            p = os.path.join(d, "f%02d.png" % i)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "%.2f" % tt,
                            "-i", src, "-frames:v", "1", "-update", "1", p])
            frames.append(p)
        ims = [Image.open(p).convert("RGB") for p in frames]
        sc = 480.0 / ims[0].width
        ims = [i.resize((int(i.width * sc), int(i.height * sc))) for i in ims]
        sh = Image.new("RGB", (480, sum(i.height for i in ims)), (0, 0, 0))
        y = 0
        for i in ims:
            sh.paste(i, (0, y))
            y += i.height
        sp = os.path.join(OUT, "sheet_%s.png" % vid)
        sh.save(sp)
        print("%-12s %dx%d %6.1fs %s" % (vid, w, h, dur, sp))


if __name__ == "__main__":
    main()
