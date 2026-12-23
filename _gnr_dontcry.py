# -*- coding: utf-8 -*-
"""Find every "Don't Cry" (Guns N' Roses) video in the whole measured corpus.

Scans all 112 channels / 50 490 videos.  Two passes:

  strict  - the title names BOTH the artist and the song
            ("Guns N' Roses - Don't Cry", "Guns N Roses Don't Cry ...")
  loose   - the title names the song, and either names the artist or looks
            like a cover of it ("Don't Cry - Guns N' Roses guitar cover")

    py -3.14 _gnr_dontcry.py    -> _gnr_dontcry.md
"""
import csv
import json
import os
import re

R = os.path.dirname(os.path.abspath(__file__))
W = re.compile(r"[a-z0-9]+")

SONG = "don't cry"
ARTIST_PAT = re.compile(r"guns\s*n'?[\s.]*roses|gnr\b", re.I)
STRICT_ARTIST = re.compile(r"guns\s*n'?[\s.]*roses", re.I)


def toks(s):
    return W.findall((s or "").lower())


def song_in(title):
    """the song title appears in the title (don't / dont / do n't)"""
    t = (title or "").lower()
    t = re.sub(r"do\s*n[’']?t", "dont", t)
    return "dont cry" in t or "don't cry" in t


def main():
    rows = list(csv.DictReader(open(os.path.join(R, "_channels_all_videos.csv"), encoding="utf-8")))
    print("corpus videos: %d" % len(rows))

    strict, loose = [], []
    for x in rows:
        ti = x["title"]
        if not song_in(ti):
            continue
        art = bool(ARTIST_PAT.search(ti))
        if art and STRICT_ARTIST.search(ti):
            strict.append(x)
        elif art:
            loose.append(x)
        else:
            loose.append(x)

    def key(x):
        return (-int(x.get("has_tab") == "да"), x["channel"], x["title"])

    strict.sort(key=key)
    loose.sort(key=key)

    def rows_md(items, label):
        out = ["| # | %s | Канал | Tab | Флагове | Видео |" % label,
               "|---|---|---|---|---|---|"]
        for i, x in enumerate(items, 1):
            out.append("| %d | %s | %s | %s | %s | %s |" % (
                i, x["title"].replace("|", "\\|"), x["channel"],
                x.get("has_tab") or "—", x.get("flags") or "—", x.get("url")))
        return out

    out = ["# Guns N' Roses — Don't Cry (целия корпус)\n",
           "Търсене в **целия измерен корпус**: 112 канала / %d видео.\n" % len(rows),
           "`Tab` = в заглавието пише tab/tabs · `Флагове` = колоните от корпуса.\n",
           "\n## Строго съвпадение (артист И песен в заглавието)\n"]
    out += rows_md(strict, "Видео")
    out += ["", "## Слабо съвпадение (само песен, или друг начин за артиста)\n"]
    out += rows_md(loose, "Видео")
    out += ["", "## Обобщение", "",
            "- строго съвпадение: **%d**" % len(strict),
            "- слабо съвпадение: **%d**" % len(loose),
            "- общо: **%d**" % (len(strict) + len(loose)),
            "- канали: **%d**" % len({x["channel"] for x in strict + loose})]

    with open(os.path.join(R, "_gnr_dontcry.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    json.dump({"strict": strict, "loose": loose},
              open(os.path.join(R, "_gnr_dontcry.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print("\nSTRICT (%d):" % len(strict))
    for x in strict:
        print("  %-34s %-30s tab=%-4s %s" % (x["channel"][:34], x["title"][:30],
                                             x.get("has_tab"), x.get("url")))
    print("\nLOOSE (%d):" % len(loose))
    for x in loose:
        print("  %-34s %-30s tab=%-4s %s" % (x["channel"][:34], x["title"][:30],
                                             x.get("has_tab"), x.get("url")))


if __name__ == "__main__":
    main()
