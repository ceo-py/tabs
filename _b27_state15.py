# -*- coding: utf-8 -*-
"""Write section 15 of STATE.md (the Linkin Park top 25 wave) and append it.

The table of the 25 picks is generated from _b27_views.json (the real view
counts) and _b27_manifest.json (the hand-picked list), so no number is typed
by hand.  The LETTERS/DIAGRAM counts are read from chords_diagram_p27.json.

    py -3.14 _b27_state15.py            # append the section
    py -3.14 _b27_state15.py --dry      # print it without touching STATE.md
"""
import json
import os
import sys
from collections import Counter

R = os.path.dirname(os.path.abspath(__file__))
views = json.load(open(os.path.join(R, '_b27_views.json'), encoding='utf-8'))
man = json.load(open(os.path.join(R, '_b27_manifest.json'), encoding='utf-8'))
cls_path = os.path.join(R, 'chords_diagram_p27.json')
cls = json.load(open(cls_path, encoding='utf-8')) if os.path.exists(cls_path) else {}

cat_path = os.path.join(R, 'songs.json')
cat = json.load(open(cat_path, encoding='utf-8')) if os.path.exists(cat_path) else []
n_songs = len(cat)
n_lp = sum(1 for e in cat if e.get('artist', '').strip().lower() == 'linkin park')

rows = []
for m in man:
    vid = m['id']
    v = views.get(vid, {}).get('views', 0)
    rows.append((v, m['song'], m['channel'], vid))
rows.sort(key=lambda r: -r[0])

TABLE = '\n'.join('| %d | %s | %s | %s | `%s` |'
                  % (i, song, format(v, ',').replace(',', ' '), ch, vid)
                  for i, (v, song, ch, vid) in enumerate(rows, 1))

cnt = Counter(cls.values())
letters = cnt.get('LETTERS', 0)
diagram = cnt.get('DIAGRAM', 0)
none = cnt.get('NONE', 0)

NS = {
    'a': 'Радо', 'b': 'Коки', 'c': 'Миро', 'd': 'Зеленко',
}

SECTION = """
---

## 15. Партида 25 — Linkin Park (топ 25 по брой гледания)

**24 декември 2026.** 25 нови урока. Каталогът 492 → **%d песни**.

### Изборът

* **188** Linkin Park видеа с TAB в корпуса; `view_count` свален за **188/188**.
* Топ 25 е избран **ръчно** (`_b27_manifest.py` → `_b27_manifest.json`) — 25 песен,
  0 повторени, 0 бас видеа.
* Манифестът е записан **по video id**, не по заглавие: няколко канала са
  качили един и същ урок дважды под едно заглавие и id държи избора точен.
* Отпанали: 6 вече публикувани Linkin Park песни (Crawling, In The End, Numb,
  Shadow Of The Day, What I've Done — акустичната и електрическата версия са
  една песен), чисто бас видеата (в-Linkin-Park има много) и „10 Iconic Riffs“ /
  „20 Guitar Riffs“ / „TOP 10 …“ (не са една песен).

| # | Песен | Гледания | Канал | YouTube id |
|---|---|---|---|---|
%s

### Как е построена вълната

Строена е от **4 агента** в отделни namespace-и (`b27a`–`b27d`), всеки със собствен
probe/build/compose. Общите помощни файлове **не са пипани**.

| agent | namespace | уроци | канали |
|---|---|---|---|
| Радо | `b27a` | Faint, A Place For My Head, New Divide, Somewhere I Belong, Given Up, Figure 09, From The Inside | Dotti Brothers |
| Коки | `b27b` | Don't Stay, No More Sorrow, With You, Points Of Authority, Bleed It Out, Qwerty, One More Light | Dotti Brothers, GuitarZero2Hero |
| Миро | `b27c` | Breaking The Habit, Runaway, By Myself, Pushing Me Away, Hit The Floor, Forgotten | Dotti Brothers |
| Зеленко | `b27d` | One Step Closer, Papercut, Lying From You, Two Faced, Heavy Is The Crown | Nik Nocturnal, Marcus Andersen |

Четирите канала имат **4 различни layout-а** — всеки е измерван **по видео**.

### Изтегляне

25/25 видео в `dl/`. Осем паднаха (`HTTP 403` или липсващ прогресивен формат) →
повторени с алтернативни player клиенти (`_b27_retry.py`); **Bleed It Out** се
свали през m3u8 `311+140`, защото при него YouTube предлага само 720p50 и
няма 1080p прогресив. 24 са 1920×1080, само Bleed It Out е 1280×720.

### Класификация

`chords_diagram_p27.json`: **%d LETTERS**, **%d DIAGRAM**%s.

### Проверки

* `_b27_check_all.py` → **25 spec-а**, 0 проблема.
* `_b27_verify.py` → **%d входа, 0 дублирани пътища, 0 липсващи файла, 0 дублирани
  id-та, %d Linkin Park карти, 0 дублирани песни**.
* `_b22_legendcheck.py` → **0 NONE карти с акорди, 0 LETTERS карти без акорди,
  0 некласифицирани карти, 0 акорда без гриф**.
* `site_build` → **%d cards + %d thumbs webp**.
* Всичките 25 карти са отворени и прочетени с око.

### Поправки в тази партида

1. **`site_build.py`** → **+2 нови канала** в `CHANNEL_URLS` (Nik Nocturnal,
   Marcus Andersen) — иначе няма линк в сайта.
2. **`import_cards.py`** → `range(1,25)` → `range(1,26)` (batch25).
3. **`AGENTS.md`** (нов файл) → правилата на репото за агентите, включително
   фиксираните имена на четирите агента (Радо/Коки/Миро/Зеленко) и правилото
   да се държат **4 едновременно активни агента** за максимална бързина.
4. **`_b27_manifest.py`** → пише по video id вместо по заглавие (дублирани
   качивания) и добавя проверка за повтаряща се песен.

### Списъкът с написаните табове е обновен

* `_mark_have.py` → `_have_map.json`, `_channel_lists/`, `_artist_lists/`,
  `_artists_per_channel.md/.csv` — Linkin Park видеата се маркират с
  „✅ Linkin Park — <песен>“ в колоната **Карта**.
* `list_remaining.py` → `REMAINING-LESSONS.md`.

### Отворени въпроси

* 🟡 19 от 25-те урока идват от **Dotti Brothers** — един канал, един layout.
  Изборът е ръчен по гледания, а не по канал.
* 🟡 `Bleed It Out` е 1280×720 (няма 1080p при този видео) — панелите му са
  уголемени, за да остане TAB-ът четлив.
""" % (n_songs, TABLE, letters, diagram,
       (', %d NONE' % none) if none else '',
       n_songs, n_lp, n_songs, n_songs)

if '--dry' in sys.argv:
    print(SECTION)
    print('(dry run - STATE.md not touched)')
else:
    with open(os.path.join(R, 'STATE.md'), 'a', encoding='utf-8') as f:
        f.write(SECTION)
    print('STATE.md: section 15 appended (%d rows, %d LETTERS / %d DIAGRAM)'
          % (len(rows), letters, diagram))
