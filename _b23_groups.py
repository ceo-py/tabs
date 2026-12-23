# -*- coding: utf-8 -*-
"""Split the NEXT 25 lessons (batch15's 18 + batch16's 7) into 4 agent groups.

REMAINING-LESSONS.md defines the order: the first 18 entries of batch15 and
the first 7 of batch16.  Four of those 25 already have a card built by an
earlier session (b23b / b23c) - they are listed separately so an agent can
audit them instead of rebuilding them.

    py -3.14 _b23_groups.py    -> gz_batches/b23{a,b,c,d}_grp.json
"""
import json
import os

R = os.path.dirname(os.path.abspath(__file__))

ALREADY_BUILT = {
    "ZyWnEL-26VY": "b23b",
    "TT9CQUz5qWw": "b23c",
    "a9fgAzcVyuY": "b23b",
    "MxQL8qDETlY": "b23c",
}

# The exact next 25 lessons, in the order of REMAINING-LESSONS.md (rows 1-25):
# 18 from batch15 + 7 from batch16.  The manifest order differs, so the list
# is explicit.
NEXT_25 = [
    "iHtNIMJmDiQ", "AHdbcD-KHXE", "hxE5Yo5R6aI", "9jSH73ybO58", "Hfwi-fAsT9I",
    "dEkHtkkBL-w", "-_QZvUqY7t0", "yASMXbB2a6Y", "i8J7nFjz_gM", "ZyWnEL-26VY",
    "TT9CQUz5qWw", "a9fgAzcVyuY", "RqsAimZAaVs", "IfLcj0S_-IM", "KXmVvZYUQfw",
    "i43b_HbgepE", "lm889zawCjQ", "FSm62X5wLIQ",
    "MxQL8qDETlY", "bGx6fTiOLo4", "P7se9cj39Kw", "s949Lv3agb8", "XLpnKdqSkj8",
    "-s5TXyaTyBQ", "f8RdxRNM6nQ",
]


def load(name):
    d = json.load(open(os.path.join(R, "gz_batches", name), encoding="utf-8"))
    return list(d.values() if isinstance(d, dict) else d)


def main():
    pool = {}
    for b in (load("batch15.json"), load("batch16.json")):
        for it in b:
            if it.get("id"):
                pool[it["id"]] = it

    missing = [i for i in NEXT_25 if i not in pool]
    if missing:
        raise SystemExit("ids not in the manifests: %s" % missing)

    target = [pool[i] for i in NEXT_25]

    built = [it for it in target if it["id"] in ALREADY_BUILT]
    todo = [it for it in target if it["id"] not in ALREADY_BUILT]

    print("target (next 25): %d   already built: %d   to build: %d"
          % (len(target), len(built), len(todo)))

    groups = {"b23a": [], "b23b": [], "b23c": [], "b23d": []}
    keys = list(groups)
    for i, it in enumerate(todo):
        groups[keys[i % 4]].append(it)

    for g, items in groups.items():
        print()
        print("=== %s  (%d)" % (g, len(items)))
        for it in items:
            print("   %-12s %-34s %s" % (it["id"], it["artist"][:34], it["song"]))
        json.dump(items, open(os.path.join(R, "gz_batches", "%s_grp.json" % g),
                              "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print()
    print("=== already built (audit only) ===")
    for it in built:
        print("   %-12s %-34s %s   [%s]" % (it["id"], it["artist"][:34],
                                             it["song"], ALREADY_BUILT[it["id"]]))
    json.dump(built, open(os.path.join(R, "gz_batches", "b23_built_grp.json"),
                          "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
