# -*- coding: utf-8 -*-
"""Build the batch-22 manifest for the next 25 lessons + the Don't Cry card.

The 25 lessons are the "next 25" of REMAINING-LESSONS.md (18 from batch15,
7 from batch16).  Four of them already have a card (b23b / b23c).  The
Guns N' Roses - Don't Cry card is a separate, new source (SAW channel).

The manifest is what `import_cards.py` reads, so it must carry every card
that is new in this wave, with the source channel named exactly as it is in
`site_build.py` -> CHANNEL_URLS.

    py -3.14 _b22_manifest.py    -> gz_batches/batch22.json + batch22_ids.txt
"""
import json
import os

R = os.path.dirname(os.path.abspath(__file__))
GZ = os.path.join(R, "gz_batches")

# the new source channel for the Don't Cry card
SAW_CHANNEL = "SAW"
SAW_CHANNEL_ID = "UCpoE9dIyuddiKUXoYYEFGpw"

DONTCRY = {
    "id": "vqEagexWIC4",
    "artist": "Guns N' Roses",
    "song": "Don't Cry",
    "tag": "Tabs + Chords",
    "rock": True,
    "out": "out_gz/Guns-N-Roses-Dont-Cry.png",
    "url": "https://www.youtube.com/watch?v=vqEagexWIC4",
    "source_channel": SAW_CHANNEL,
}


def load(name):
    d = json.load(open(os.path.join(GZ, name), encoding="utf-8"))
    return list(d.values() if isinstance(d, dict) else d)


def main():
    pool = {}
    for b in (load("batch15.json"), load("batch16.json")):
        for it in b:
            if it.get("id"):
                pool[it["id"]] = it

    ids = json.load(open(os.path.join(R, "gz_batches", "b23_built_grp.json"),
                         encoding="utf-8"))
    built = [it["id"] for it in ids]

    # the 21 the agents are building right now
    todo = []
    for g in ("b23a", "b23b", "b23c", "b23d"):
        todo += json.load(open(os.path.join(GZ, "%s_grp.json" % g), encoding="utf-8"))
    todo_ids = {it["id"] for it in todo}
    print("agents build %d, already built %d" % (len(todo_ids), len(built)))

    rows = []
    for vid in built:
        it = dict(pool[vid])
        it["source_channel"] = "GuitarZero2HeroExpress"
        rows.append(it)
    for it in todo:
        it = dict(it)
        it["source_channel"] = "GuitarZero2HeroExpress"
        rows.append(it)

    # Don't Cry is NOT a GuitarZero2HeroExpress lesson - it comes from SAW
    rows.append(dict(DONTCRY))

    out = os.path.join(GZ, "batch22.json")
    json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(GZ, "batch22_ids.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(r["id"] for r in rows))
    print("\n%s: %d cards" % (out, len(rows)))
    for r in rows:
        print("  %-12s %-34s %-30s %s" % (r["id"], r["artist"][:34],
                                          r["song"][:30], r["out"]))


if __name__ == "__main__":
    main()
