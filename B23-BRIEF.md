# B23 BRIEF — resumed batches 15 + 16 (36 GuitarZero2HeroExpress songs)

Batches 15 and 16 were deferred earlier (STATE.md §2). Their manifests are ready
(`gz_batches/batch15.json` — 18 songs left, `gz_batches/batch16.json` — 18 songs
left; the other entries of both files are already published). All 36 videos are
downloaded. This wave produces one lesson card per song.

Read this whole file before starting. Do NOT edit the files it names — make your
own copies in your own namespace.

---

## 1. What we make

One PNG card per song, built ONLY from video frames:

* title (song name, caps) + subtitle (`ARTIST  ·  Guitar Cover  ·  TAG  ·  GuitarZero2HeroExpress`)
* panels cropped straight out of the video at a timestamp, each with the section
  title exactly as the video shows it (TAB · VERSE / CHORD PATTERN & STRUMMING · CHORUS …)
* bottom note with the chords and strumming read off those panels
* video link bottom-left, footer `GuitarZero2HeroExpress` bottom-right

### Absolute rule

**Content comes ONLY from video frames.** Never reconstruct chords, progressions
or strumming from memory. If the video shows no strumming panel, skip that
section and say so in the note. Fewer honest sections beat invented content.
If you are not sure what is on screen — read the frame again.

---

## 2. Namespace and setup (once per agent)

Namespaces for this wave: **b23a, b23b, b23c, b23d** (9 songs each).
Create files ONLY inside: `b23X_*.py`, `b23X_spec/`, `frames/b23X_*`.

Setup (exact one-line edits):

```powershell
Copy-Item b13_survey.py  b23X_survey.py    # change: base = 'frames/b13_%s' % vid  ->  'frames/b23X_%s' % vid
Copy-Item b13_build.py   b23X_build.py     # change: SPEC_DIR = 'b23X_spec'  AND  from b13_compose import make_card -> from b23X_compose import make_card
Copy-Item b20a_compose.py b23X_compose.py  # change: SOURCE = 'Lex Guitar Tabs' -> 'GuitarZero2HeroExpress'
```

`b20a_compose.py` is the composer with both known defects fixed (note_extra
`- 1` instead of `- 2`; wrap_note keeps multi-space separators as ` · `).
Do NOT use `b13_compose.py` directly — its note area clips the last line.

---

## 3. Videos

`dl/w4_<ID>.mp4` (all 36 present; `dl/gz_<ID>.mp4` also exists — the build
script picks `w4_` first). Videos are 1920×1080, standard GZ2H layout:

```
x=0..260      vertical chord diagram column (wood) — usually skipped
y=558..620    red section-title bar (VERSE/CHORUS/BRIDGE/INTRO …)
y=620..1078   white 6-line TAB sheet
```

Typical panel crop for this layout: `[262, 558, 1658, 520]` (bar + sheet).
Trust the per-video survey montage over this hint — layouts can vary.

⚠️ ffmpeg crop rounds odd `y` down: every `y` and every height in a bbox must
be **EVEN**, otherwise a dark row leaks into the panel top edge.

---

## 4. Step 1 — survey

```powershell
py -3.14 b23X_survey.py dl/w4_<ID>.mp4 <ID> 4
```

Writes `frames/b23X_<ID>/survey.png` + `sections.json`. The montage shows every
section: caption `#n t=<ranges> crop=[x,y,w,h]`, the upright section-title strip,
and the panel crop. **Read survey.png with the image tool** — that is how you
learn the sections, their times and the crop boxes.

---

## 5. Step 2 — spec

Write `b23X_spec/<ID>.json`:

```json
{
  "title": "SONG TITLE IN CAPS",
  "subtitle": "ARTIST  ·  Guitar Cover  ·  Tabs + Chords  ·  GuitarZero2HeroExpress",
  "out": "out_gz/Exactly-As-In-The-Manifest.png",
  "panels": [
    {"label": "TAB  ·  VERSE", "t": 30, "bbox": [262, 558, 1658, 520],
     "png": "frames/b23X_<ID>/p_verse.png"}
  ],
  "note": "Chords: Em Am D7 G   Strumming: D-D-D-D-D-D (accent on 1)",
  "diagram": "LETTERS"
}
```

* `out` — **exactly** the value from `gz_batches/batch15.json` / `batch16.json`.
* `label` — the section title as printed on screen.
* `t` — a second inside that section where the sheet is fully visible.
* `bbox` — `[x, y, w, h]` in source pixels; `y` and `h` **even**.
* `note` — chords and strumming read off the panels. Separate fields with
  **triple spaces** (`Chords: …   Strumming: …`) — the composer keeps them
  visible as ` · `. If the video shows no strumming: write
  `Strumming: not shown in the video` (honest, short).
  ⚠️ Every chord you name in the note must be VISIBLE in one of the panels —
  never list chords you cannot show.
* `diagram` — mandatory, one of:
  * `LETTERS` — letter chord names are readable on the card (Am, Em, C, G …)
  * `DIAGRAM` — only fret diagrams / TAB, no letter names
  * `NONE` — the video shows no notation at all

Artist names: use the manifest string, but drop glyphs Arial cannot render
(e.g. the 🤠 in "Lil Nas X Billy Ray Cyrus 🤠") — a tofu box on the card is a
defect. The `out` filename stays exactly as in the manifest.

Format example of a finished spec: `b15_spec/lvDA4pEHNeY.json` (published card).

---

## 6. Step 3 — build

```powershell
py -3.14 b23X_build.py <ID> [<ID> ...]
```

Renders each spec to its `out` path in `out_gz/`.

---

## 7. Step 4 — visual verification (mandatory)

Read every finished PNG with the image tool. Check:

1. No panel clipped (the TAB staff must be fully visible).
2. No black bars, faces, guitar or video junk inside panels.
3. Title and subtitle intact; subtitle contains the exact channel name.
4. The note at the bottom is NOT cut off (3–6 lines — all visible).
5. Section titles are the real ones from the video.
6. Every chord named in the note is visible in some panel.

If something is wrong → fix bbox/timestamp in the spec, re-render, read again.
Never accept a card you have not seen.

---

## 8. What is NOT done

* Do not edit shared files: `card.py`, `compose_lib.py`, `survey.py`,
  `montage.py`, `PLAYBOOK.md`, `PLAYBOOK-GZ.md`, `b13_*.py`, `b20*_*.py`,
  `b15_*`, `b16_*`, `import_cards.py`, `site_build.py`, `songs.json`,
  `chords.json`, `chords_has_diagram.json`, `chords_diagram_p*.json`.
* No git operations (add/commit/push) — the orchestrator commits.
* No files outside your namespace.

---

## 9. Report

* Table: song → card path → sections (labels + times) → chords/strumming read
  → `diagram` value
* Measured geometry (bboxes) per video
* Every problem found and how it was fixed
* Confirmation that every PNG was viewed with the image tool
