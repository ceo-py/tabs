# B27 BRIEF — Linkin Park top 25 (batch 26)

This wave publishes **25 Linkin Park lesson cards**. The 25 songs are the most
viewed Linkin Park tab/lesson videos in the corpus, one card per song, and no
song that already has a card on the site is repeated.

Read this whole file before starting. Do NOT edit any file it names — work
inside your own namespace (`b27X_*`, `b27X_spec/`, `frames/b27X_*`).

---

## 1. What we make

One PNG card per song, built ONLY from video frames:

* title = the song name in CAPS, subtitle = `Linkin Park  ·  <tag>  ·  <source channel>`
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

⚠️ **Every chord you write in the note MUST be VISIBLE in one of your panels.**
If a chord you can read is not shown by any panel, add a panel that shows it
(a bigger crop, another timestamp, a second crop of the same screen). Never
delete a chord from the note to make the panels look consistent.

### Bass videos

Linkin Park has a lot of **bass cover** videos (titles like „… Bass Cover (+ Tab)“).
The site publishes **guitar** lessons only — a video whose notation is a bass
staff is not a guitar lesson. Skip a bass-only video and say so in your report.

---

## 2. Namespace and helpers (already prepared — use them as they are)

Your namespace is **b27X** where X is your letter. These files exist already
and are yours:

| file | what it does |
|---|---|
| `b27X_probe.py` | dumps a frame grid of one video |
| `b27X_build.py` | renders a spec into a card PNG (supports a per-panel `zoom`) |
| `b27X_compose.py` | the card composer (private copy) |
| `_b27X.json` | **your assignment** — song, video id, channel, exact `out` path |

You may edit the three `b27X_*.py` files if you need to — but **only** your own
copies.

### What you must NOT edit

`card.py`, `compose_lib.py`, `survey.py`, `montage.py`, `PLAYBOOK.md`,
`PLAYBOOK-GZ.md`, `b13_*.py`, `b2*_*.py`, `b26*_*.py`, `import_cards.py`,
`site_build.py`, `songs.json`, `chords.json`, `chords_has_diagram.json`,
`chords_diagram_p*.json`, `gz_batches/*.json`, and the other agents'
`b27Y_*` files.

### No git operations

No `git add` / `commit` / `push` — the orchestrator commits.

---

## 3. Your videos

Read your assignment file first:

```powershell
py -3.14 -c "import json;[print(x['song'],'|',x['channel'],'|',x['id'],'|',x['out']) for x in json.load(open(r'D:\MiniMax Code Repos\Guitar Lessons\_b27X.json',encoding='utf-8'))]"
```

The video file is `dl/<ID>.mp4` (no prefix). If a file is missing, report it
and skip that song — do not download anything yourself.

---

## 4. Step 1 — look at the video

```powershell
py -3.14 b27X_probe.py <ID> 5
```

* writes `frames/b27X_<ID>/p/p_0001.png …` (one frame every 5 s) and
* writes `frames/b27X_<ID>/grid.png` — a labelled contact sheet
* writes `frames/b27X_<ID>/index.txt` — `timestamp  frame path` per line

**Read `grid.png` with the image tool.** That single image shows you the whole
layout: where the TAB sheet is, whether there is a chord box, whether there is
a strumming diagram, and at which point in the video each thing appears.

Then open the individual frames (`frames/b27X_<ID>/p/p_00NN.png`) with the
image tool to read the actual notes. The grid tiles are too small to read the
TAB text — always open the full-size frame before you write a chord into the
note.

⚠️ **The probe frame index is not the timestamp.** The `fps=1/5` filter picks
frames at its own moments, so `p_0024` is NOT the frame at t=120 s. Measure
every bbox on a frame extracted with the same `-ss` seek the builder uses:

```powershell
ffmpeg -y -v error -ss 120 -i dl/<ID>.mp4 -frames:v 1 frames/b27X_<ID>/exact.png
```

Several channels show the notation only for a second or two at a time
(GuitarZero2Hero, DadRock TABS), so the exact frame matters.

The channels have **different layouts**. Do not assume anything from
another video — measure every video on its own. Typical shapes you may meet:
a full-width white TAB sheet, a scrolling tab strip at the bottom, a
Guitar-Pro score in the lower half, a small chord box in a corner, a
guitar + bass lesson page (crop only the **guitar** part). What matters is
only what is visible.

### Layout hints from the previous wave (verify, do not trust blindly)

* **Dotti Brothers** (19 of the 25 videos here) — a **full-width black TAB
  strip at the bottom of the frame**, with the tuning column on the far left
  (x ≈ 0–60). The six staff lines sit at a different height in every video
  (in the last wave: 857/895/935/971/1011/1049 for one song, 757… for
  another, 873/911/947/983/1021/1057 for a third, 851/887/923/962/998/1034
  for a fourth) and a `p.m.` rhythm row sits *below* the lowest staff line in
  some of them. **Measure the strip top edge and the first staff line on
  your own frame** — a guitar or a headstock sometimes bleeds through the
  strip, and a couple of videos had a faint guitar silhouette that no
  timestamp removed.
* **Nik Nocturnal** and **Marcus Andersen** are new — nobody has measured
  them yet. Start from the contact sheet.
* **GuitarZero2Hero** — the notation is often on screen for only a second
  or two; pick the exact second, not a rounded one.

⚠️ ffmpeg crop rounds odd `y` down: **every `y` and every height in a bbox must
be EVEN**, otherwise a dark row leaks into the top edge of the panel. The same
is true for the width — an odd width comes back one pixel narrower.

⚠️ Some sources are 360p or show the notation in a small overlay. In that case
add `"zoom": 2` (or 3, 4) to the panel — the builder upscales the crop so the
TAB stays readable. Nothing is invented, it is a plain pixel upscale.

---

## 5. Step 2 — the spec

Write `b27X_spec/<ID>.json`:

```json
{
  "title": "SONG TITLE IN CAPS",
  "subtitle": "Linkin Park  ·  Tabs + Chords  ·  Dotti Brothers",
  "source": "Dotti Brothers",
  "tag": "Tabs + Chords",
  "out": "out_gz/Linkin-Park-In-The-End.png",
  "panels": [
    {"label": "TAB  ·  VERSE", "t": 30, "bbox": [248, 560, 1672, 516],
     "png": "frames/b27X_<ID>/p_verse.png", "zoom": 1}
  ],
  "note": "Chords: Am Dm G C   Strumming: D-D-D-D",
  "diagram": "LETTERS"
}
```

* `title` — the song name in CAPS, as in your assignment (`out` name is
  `Linkin-Park-<Song>.png`).
* `subtitle` — `Linkin Park  ·  <tag>  ·  <source channel>`; the channel string
  must be **exactly** the one from `_b27X.json`.
* `source` — the channel string again (it is the footer of the card).
* `tag` — one of `Tabs + Chords`, `Tabs`, `Punk Lesson`, `Acoustic`,
  `Bass & Guitar Lesson` — pick what the video really shows.
* `out` — **exactly** the `out` value from `_b27X.json`.
* `label` — the section title as printed on screen (if the video shows no
  section title, use a descriptive label such as `TAB  ·  CHORDS`).
* `t` — a second inside that section where the sheet is fully visible.
* `bbox` — `[x, y, w, h]` in source pixels; `x`, `y`, `w`, `h` **even**.
* `png` — where the build script writes the crop, e.g.
  `frames/b27X_<ID>/p_verse.png`. One file per panel, a distinct name each.
* `zoom` — optional, default 1. Use 2/3/4 only when the source is low-res or
  the notation is tiny; then the panel PNG is that many times the bbox.
* `note` — chords and strumming read off the panels. Separate fields with
  **triple spaces** (`Chords: …   Strumming: …`) — the composer keeps them
  visible as ` · `. If the video shows no strumming, write
  `Strumming: not shown in the video`. If the video shows no chord names at
  all, write `Chords: not shown in the video`.
* `diagram` — mandatory, one of:
  * `LETTERS` — letter chord names are readable on the card (Am, Em, C, G …)
  * `DIAGRAM` — only fret diagrams / TAB, no letter names
  * `NONE` — the video shows no notation at all

⚠️ Arial (the card font) has **no `♩` glyph** — it renders as a tofu box.
Write the tempo as `tempo = 78`. Write flats as ASCII `Bb`, `Eb`, `Db`.

A finished spec from the previous wave: `b26d_spec/1vCaTqZSvvk.json`.

---

## 6. Step 3 — build

```powershell
py -3.14 b27X_build.py <ID> [<ID> ...]
```

Renders every spec in `b27X_spec/` to its `out` path in `out_gz/`.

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
8. No tofu box (□) anywhere — that means a glyph Arial does not have.

If something is wrong → fix the bbox / timestamp in the spec, re-render,
read the PNG again. **Never accept a card you have not seen.**

---

## 8. Report

* Table: song → card path → sections (labels + times) → chords/strumming read
  → `diagram` value
* Measured geometry (bboxes) per video
* Every problem found and how you fixed it
* Explicit confirmation that you viewed every finished card PNG with the image tool
