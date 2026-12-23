# B25 BRIEF — Nirvana top 25 (batch 24)

This wave publishes **25 Nirvana lesson cards**. The 25 songs are the most
viewed Nirvana tab/lesson videos in the corpus, one card per song, and no
song that already has a card on the site is repeated.

Read this whole file before starting. Do NOT edit any file it names — work
inside your own namespace (`b25X_*`, `b25X_spec/`, `frames/b25X_*`).

---

## 1. What we make

One PNG card per song, built ONLY from video frames:

* title = the song name in CAPS, subtitle = `Nirvana  ·  <tag>  ·  <source channel>`
* panels cropped straight out of the video at a timestamp, each with the
  section title exactly as the video shows it (TAB · VERSE / CHORD PATTERN ·
  CHORUS …)
* bottom note with the chords and strumming read off those panels
* the YouTube link bottom-left, the source channel bottom-right

### Absolute rule

**Content comes ONLY from video frames.** Never reconstruct chords, progressions
or strumming from memory or from what you know about the song. If the video
shows no strumming panel, skip that section and say so in the note. Fewer
honest sections beat invented content. If you are not sure what is on screen,
read the frame again.

⚠️ **Every chord you name in the note must be VISIBLE in one of the panels.**
If a chord you can read is not in any panel, do not list it — instead add
another panel that shows it (a bigger crop, another timestamp, a second crop
of the same screen). Never delete a chord from the note to make the panels
look consistent.

---

## 2. Namespace and helpers (already prepared — use them as they are)

Your namespace is **b25X** where X is your letter. These files exist already
and are yours:

| file | what it does |
|---|---|
| `b25X_probe.py` | dumps a frame grid of one video |
| `b25X_build.py` | renders a spec into a card PNG |
| `b25X_compose.py` | the card composer (private copy) |
| `_b25X.json` | **your assignment** — song, video id, channel, exact `out` path |

You may edit the three `b25X_*.py` files if you need to — but **only** your own
copies.

### What you must NOT edit

`card.py`, `compose_lib.py`, `survey.py`, `montage.py`, `PLAYBOOK.md`,
`PLAYBOOK-GZ.md`, `b13_*.py`, `b2*_*.py`, `import_cards.py`, `site_build.py`,
`songs.json`, `chords.json`, `chords_has_diagram.json`,
`chords_diagram_p*.json`, `gz_batches/*.json`, and the other agents'
`b25Y_*` files.

### No git operations

No `git add` / `commit` / `push` — the orchestrator commits.

---

## 3. Your videos

Read your assignment file first:

```powershell
py -3.14 -c "import json;[print(x['song'],'|',x['channel'],'|',x['id'],'|',x['out']) for x in json.load(open(r'D:\MiniMax Code Repos\Guitar Lessons\_b25X.json',encoding='utf-8'))]"
```

The video file is `dl/<ID>.mp4` (no prefix). If a file is missing, report it
and skip that song — do not download anything yourself.

---

## 4. Step 1 — look at the video

```powershell
py -3.14 b25X_probe.py <ID> 5
```

* writes `frames/b25X_<ID>/p/p_0001.png …` (one frame every 5 s) and
* writes `frames/b25X_<ID>/grid.png` — a labelled contact sheet
* writes `frames/b25X_<ID>/index.txt` — `timestamp  frame path` per line

**Read `grid.png` with the image tool.** That single image shows you the whole
layout: where the TAB sheet is, whether there is a chord box, whether there is
a strumming diagram, and at which point in the video each thing appears.

Then open the individual frames (`frames/b25X_<ID>/p/p_00NN.png`) with the
image tool to read the actual notes. The grid tiles are too small to read the
TAB text — always open the full-size frame before you write a chord into the
note.

These 12 channels have **12 different layouts**. Do not assume anything from
another video — measure every video on its own. Typical shapes you may meet:
a full-width white TAB sheet, a vertical scroll of tabs, a small chord box
next to the player, a separate "strumming pattern" panel, a scrolling tab
line at the bottom of the screen. What matters is only what is visible.

⚠️ ffmpeg crop rounds odd `y` down: **every `y` and every height in a bbox must
be EVEN**, otherwise a dark row leaks into the top edge of the panel.

---

## 5. Step 2 — the spec

Write `b25X_spec/<ID>.json`:

```json
{
  "title": "SONG TITLE IN CAPS",
  "subtitle": "Nirvana  ·  Tabs + Chords  ·  Mr. Tabs (real)",
  "source": "Mr. Tabs (real)",
  "tag": "Tabs + Chords",
  "out": "out_gz/Nirvana-In-Bloom.png",
  "panels": [
    {"label": "TAB  ·  VERSE", "t": 30, "bbox": [248, 560, 1672, 516],
     "png": "frames/b25X_<ID>/p_verse.png"}
  ],
  "note": "Chords: Am Dm G C   Strumming: D-D-D-D",
  "diagram": "LETTERS"
}
```

* `title` — the song name in CAPS, as in your assignment (`out` name is
  `Nirvana-<Song>.png`).
* `subtitle` — `Nirvana  ·  <tag>  ·  <source channel>`; the channel string
  must be **exactly** the one from `_b25X.json`.
* `source` — the channel string again (it is the footer of the card).
* `tag` — one of `Tabs + Chords`, `Tabs`, `Acoustic`, `Fingerstyle`, `Lesson`
  — pick what the video really shows.
* `out` — **exactly** the `out` value from `_b25X.json`.
* `label` — the section title as printed on screen (if the video shows no
  section title, use a descriptive label such as `TAB  ·  CHORDS`).
* `t` — a second inside that section where the sheet is fully visible.
* `bbox` — `[x, y, w, h]` in source pixels; `y` and `h` **even**.
* `png` — where the build script writes the crop, e.g.
  `frames/b25X_<ID>/p_verse.png`. One file per panel, a distinct name each.
* `note` — chords and strumming read off the panels. Separate fields with
  **triple spaces** (`Chords: …   Strumming: …`) — the composer keeps them
  visible as ` · `. If the video shows no strumming, write
  `Strumming: not shown in the video`. If the video shows no chord names at
  all, write `Chords: not shown in the video`.
* `diagram` — mandatory, one of:
  * `LETTERS` — letter chord names are readable on the card (Am, Em, C, G …)
  * `DIAGRAM` — only fret diagrams / TAB, no letter names
  * `NONE` — the video shows no notation at all

A finished spec from the previous wave: `b23d_spec/9jSH73ybO58.json`.

---

## 6. Step 3 — build

```powershell
py -3.14 b25X_build.py <ID> [<ID> ...]
```

Renders every spec in `b25X_spec/` to its `out` path in `out_gz/`.

---

## 7. Step 4 — visual verification (mandatory)

Read **every** finished PNG with the image tool. Check:

1. No panel clipped — the TAB staff must be fully visible.
2. No black bars, faces, guitar or video junk inside panels.
3. Title and subtitle intact; the subtitle contains the exact channel name.
4. The note at the bottom is NOT cut off (3–6 lines — all visible).
5. Section titles are the real ones from the video.
6. Every chord named in the note is visible in some panel.
7. The footer shows the channel name, bottom-right.

If something is wrong → fix the bbox / timestamp in the spec, re-render,
read the PNG again. **Never accept a card you have not seen.**

---

## 8. Report

* Table: song → card path → sections (labels + times) → chords/strumming read
  → `diagram` value
* Measured geometry (bboxes) per video
* Every problem found and how it was fixed
* Explicit confirmation that every PNG was viewed with the image tool
