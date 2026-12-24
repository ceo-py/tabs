# PLAYBOOK-FAST — the fast path for extracting a TAB card

Read this instead of `B<N>-BRIEF.md` when a wave's videos use a **TAB-strip
layout** (a wide black strip with six dashed staff lines drawn over the
video, e.g. Dotti Brothers).

Why this file exists: the old flow made every agent re-derive the same
geometry per video, and every agent read the video frame by frame. That cost
both wall-clock and vision tokens. The tools below do the measuring, so an
agent only has to *look* and *confirm*.

---

## The one rule

**Content comes ONLY from video frames.** The detector reads frames, the OCR
reads frames, but **every chord you write in the note must be visible in one
of your panels**, and every panel must be a crop of the video. If the OCR
says `Em` you must see `Em` in a panel before you write it.

---

## Step 1 — detect (one command, no vision cost)

```powershell
py -3.14 tabstrip.py <VIDEO_ID>
```

It writes into `frames/det_<VIDEO_ID>/`:

| file | what it is |
|---|---|
| `sheet.png` | **the only image you need to open** — every candidate panel, labelled with its `t=` |
| `panels.json` | the panel geometry, ready for the spec: `label`, `t`, `bbox`, `png` |
| `panels/p0.png` … | the cropped panels (already cut with the builder's `-ss` seek) |
| `panels.txt` | one line per panel: `t`, `bbox`, and where the tuning column sits |

Options: `--width 1400` (panel width, default) and `--max 4` (how many panels).

**If it prints `NO STRIP FOUND`, this layout is not a strip — measure it by
hand** the old way (probe → read frames → measure → crop). Do not force it.

That refusal is deliberate and tested: on the b27 wave the detector matched
**20 of 25** hand-measured cards (all 18 Dotti Brothers videos, plus the 720p
`Bleed It Out`) and **refused the other 5** — GuitarZero2Hero's white sheet,
Nik Nocturnal's standard notation and Marcus Andersen's Guitar-Pro score. A
detector that crops the wrong thing is worse than no detector.

### Why the timestamps are trustworthy

`tabstrip.py` samples with `select='not(mod(n,K))'` + `-fps_mode passthrough`,
which keeps the **source** PTS. The kept frame *k* is pixel-identical to the
source frame at `t = k*K/fps` (verified: mean abs diff 0.00).

`fps=1/N` does **not** do that — it renumbers its output, so the frame index
is not the second in the video. Measured on `7a8CDkHeBss`: `fps=1/20` index 1
is really `t=20.5`, index 2 really `t=43.75`. **Never write a `t` from a
`fps=` frame index.**

---

## Step 2 — look at ONE image

Open `frames/det_<VIDEO_ID>/sheet.png` with the image tool. That single read
tells you the layout, the panels and their seconds. Then open
`frames/det_<VIDEO_ID>/panels/pN.png` **only** when you need to read a chord
name or fret number that the sheet is too small for — a panel crop is
1400×176, i.e. **8× fewer pixels** than the 1920×1080 source frame.

Do not open the source video frames. Do not open a full-frame contact sheet.
Both are wasted vision tokens.

Check on the sheet:

1. The strip is fully visible in every panel — all six lines, tuning column
   on the left, nothing cut off.
2. No guitar, face or headstock inside a panel.
3. The panels show **different** parts of the tab (the strip scrolls).
4. The tuning column reads `Eb Bb Gb Db Ab Eb` — read it off the sheet and put
   it in the `label`. (OCR was tried and rejected: it dropped note names and
   left stray characters. The sheet is legible, so the sheet is the truth.)

---

## Step 3 — write the spec

Copy `panels.json` into `b<NN>x_spec/<VIDEO_ID>.json` and fill in the fields
the detector does not know:

```json
{
  "title": "SONG TITLE IN CAPS",
  "subtitle": "Linkin Park  ·  Tabs + Chords  ·  Dotti Brothers",
  "source": "Dotti Brothers",
  "tag": "Tabs",
  "out": "out_gz/Linkin-Park-<Song>.png",
  "panels": [
    {"label": "TAB  ·  Eb Bb Gb Db Ab Eb", "t": 12.01,
     "bbox": [0, 880, 1400, 172], "png": "frames/det_<ID>/panels/p0.png", "zoom": 1}
  ],
  "note": "Chords: not shown in the video   Strumming: not shown in the video",
  "diagram": "DIAGRAM"
}
```

* `bbox` — take it from `panels.json`. `x`, `y`, `w`, `h` must all be **even**
  (the detector already does this; an odd `y` drags a dark row into the panel's
  top edge).
* `label` — the section title as printed on screen, plus the tuning names you
  read off the sheet (e.g. `TAB  ·  Eb Bb Gb Db Ab Eb`). If the panel continues
  the previous one, add `·  CONTINUED` the way the earlier waves did.
* `note` — separate the fields with **triple spaces** (the composer shows them
  as ` · `). Write `not shown in the video` for anything the video does not
  show. If the video shows no strumming diagram, say so — do not invent one.
* `diagram` — `DIAGRAM` (only TAB / fret numbers), `LETTERS` (letter chord
  names are readable) or `NONE`.

---

## Step 4 — build

```powershell
py -3.14 b<NN>x_build.py <VIDEO_ID>
```

The builder re-crops every panel from the video with the spec's own `t` and
`bbox`, so the PNG on disk is reproducible from the spec alone.

---

## Step 5 — verify

Run the wave's checks, then open the finished card:

```powershell
py -3.14 _b<NN>_check_all.py    # even bbox, panel size, no dark rows
py -3.14 _b<NN>_tcheck.py       # every panel reproducible from (t, bbox)
py -3.14 _b<NN>_verify.py       # no duplicate paths / ids / songs
```

Then read the finished card PNG with the image tool — that read is required
and is not optional. Check: no clipped panel, no black bars, title and
subtitle intact, the note not cut off, the footer carrying the channel name,
and no `□` tofu box (Arial has no `♩` — write `tempo = 78`).

---

## What this saves

Measured on the b27 wave (25 videos, 4 agents):

| | old flow | with `tabstrip.py` |
|---|---|---|
| geometry per video | measured by hand, ~4 bespoke scripts per agent | one command |
| images opened per video | full-frame grid (3.70 MP) + 1920×1080 frames (2.04 MP each) | one sheet (0.9 MP) + a 1400×176 panel (0.25 MP) when needed |
| timestamp source | `fps=` index, drifts up to 3.75 s | `select=` source PTS, exact |
| frames written to disk | 75,476 files / 17 GB for the wave | 0 (the detector pipes into numpy) |

---

## When NOT to use this

`tabstrip.py` handles **one** layout: a wide black strip with six dashed staff
lines near the bottom of the frame. It does not handle:

* GuitarZero2HeroExpress's white sheet with a red section bar → use the
  existing `b13_survey.py` / `b16_prep.py` survey tools, they already automate
  that layout (392 of the 517 published cards);
* a Guitar-Pro score, a PiP overlay or a chord box in a corner → measure by
  hand.

Each channel family gets its own detector. Write one, validate it against
that family's hand-measured specs (like `_b27_tcheck.py` does), and the next
wave of that channel costs nothing to set up.
