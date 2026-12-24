# AGENTS.md — working rules for this repository

TABS 90 is a static site of guitar-lesson cards (TAB + chord shapes + strumming
patterns). Every card is built **only from video frames**. Read `STATE.md` for
the project state and the history of the waves, `PLAYBOOK.md` for the card
extraction workflow, `B2*-BRIEF.md` for the per-wave briefs.

**Read `PLAYBOOK-FAST.md` before you start a wave.** It is the cheap path:
a shared detector measures the video for you and hands you ONE image to look
at, instead of one script + one full-res frame per video. Writing your own
measurement script per video is what made the earlier waves slow and
token-heavy.

## 1. Parallel work — always fill every agent slot

Independent sub-tasks run **in parallel in child agents**, never one after
another. This repo's limit is **4 simultaneously active agents** — keep all 4
busy whenever there is independent work left, because every card, every video
measurement and every check is an independent task. Maximum speed, maximum
throughput.

When you split a wave:

* give every agent its **own namespace** (`bNNx_probe/build/compose.py`,
  `bNNx_spec/`, `frames/bNNx_*/`) and its **own assignment file** (`_bNNx.json`
  with song, video id, channel and the exact `out` path);
* group videos of the same source channel into the same agent — one layout per
  agent, measured once;
* **agents never run git commands** — the parent session stages, commits,
  pushes and deploys.

### The four agents — fixed names

The four parallel slots always carry the same four names, so every wave's
report and every stop instruction is unambiguous:

| agent | namespace letter | how to identify it |
|---|---|---|
| **Радо** | `a` | namespace `bNNa_*`, spec dir `bNNa_spec/` |
| **Коки** | `b` | namespace `bNNb_*`, spec dir `bNNb_spec/` |
| **Миро** | `c` | namespace `bNNc_*`, spec dir `bNNc_spec/` |
| **Зеленко** | `d` | namespace `bNNd_*`, spec dir `bNNd_spec/` |

* Every agent signs its report with
  `Агент: <име> (<namespace>) — <брой> урока, <канали>`.
* When you start an agent, tell it which of the four names it carries — that is
  what makes the report and the stop instruction unambiguous.
* To stop one of them, stop that agent's background task — the other three
  keep working. Never cancel the whole wave because one slot misbehaves.


## 2. The card invariants — do not break them

* **Content comes ONLY from video frames.** Never reconstruct chords,
  progressions, strumming or positions from memory. If the video shows no
  strumming, the section is dropped and the note says so.
* **Every chord written in a note must be visible in one of the card's
  panels.** If a readable chord has no panel, add a panel — never delete the
  chord.
* **One card per song.** Songs that already have a card in `songs.json` are
  skipped, including other versions of the same song.
* **All bbox `x`, `y`, `w`, `h` must be even.** ffmpeg aligns the crop to the
  chroma grid: an odd width comes back one pixel narrower, an odd `y` drags a
  dark row into the top edge of the panel.
* **Only guitar lessons are published** — pure bass videos are skipped.
* "Top 10 …", "10 Iconic Riffs" style videos are not a single song — skipped.
* The card subtitle and footer channel must be **exactly** the channel string
  from the assignment file, and that channel needs an entry in
  `CHANNEL_URLS` in `site_build.py`.

### The detector, not the eyeball

If a shared detector covers the channel's layout, **use it and do not write
your own measurement script**:

```powershell
py -3.14 tabstrip.py <VIDEO_ID>     # TAB-strip channels (Dotti Brothers & co)
```

It returns the panel geometry and a single contact sheet. If it prints
`NO STRIP FOUND`, the layout is not one it knows — measure that video by hand
and say so in your report, so the next wave can get a detector for it.

**Never take a timestamp from a `fps=` filter's frame index** — it renumbers
its output, so the index is not the second in the video (measured: index 1 of
`fps=1/20` is really t=20.5). Use `select='not(mod(n,K))'` with
`-fps_mode passthrough`, which keeps the source PTS.

### Spend your tokens where they matter

* Open the **panel crop** (1400×176), never the 1920×1080 source frame — the
  crop carries the same text in 8× fewer pixels.
* Open **one** contact sheet per video, not one frame per candidate second.
* Machine checks (`_bNN_check_all.py`, `_bNN_tcheck.py`) are free — run them
  before you open an image, so you only look at what they could not verify.

## 3. The pipeline — keep this order

```
import_cards.py  ->  merge_chord_diagrams.py  ->  chord_extract.py
                 ->  chord_shapes.py  ->  site_build.py
```

* `songs.json` is the single source of truth; `import_cards.py` keeps manual
  edits, so never run it with `--force` over hand-tuned entries.
* `import_cards.py` reads `gz_batches/batch<N>.json` — bump its `range()` when
  a new batch file is added.
* `site_build.py` is slow (webp, method 6) — run it in the background.
* `chord_extract.py` is case-sensitive on the quality suffix (`Am7`/`Bb`/`Eb`
  work, `AM7`/`AM` stay silent) — write chord names in that style.

## 4. Checking a wave before it ships

```powershell
py -3.14 _bNN_fixbbox.py --build     # one run only: after it the specs are even
py -3.14 _bNN_check_all.py           # even bboxes, panel size, no dark rows
py -3.14 _bNN_verify.py              # no duplicate paths / ids / songs
py -3.14 _b22_legendcheck.py         # 0 NONE cards with chords, 0 LETTERS without
```

Then open every finished card PNG with the image tool — never ship a card that
nobody has looked at.

## 5. Repo hygiene

* Commit with **explicit paths** (`git -C <repo> add -- <path> …`), never
  `git add -A`; write files with the `write`/`edit` tools, not through the
  shell.
* Delete only with the recoverable delete: `rm -- '<path1>' '<path2>'`.
* The shared helper files (`card.py`, `compose_lib.py`, `survey.py`,
  `montage.py`, `PLAYBOOK*.md`, `b13_*.py`, `b2*_*.py`) are **not edited by
  agents** — a wave copies them into its own namespace.
* After every wave: regenerate the research lists (`_mark_have.py`,
  `list_remaining.py`) so the already-covered videos do not get picked again,
  update `STATE.md` with a new section, commit, push and deploy.
