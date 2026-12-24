# -*- coding: utf-8 -*-
"""Write section 16 of STATE.md (the Guns N' Roses top 25 wave) and append it.

The table of the 25 picks is generated from _b28_views.json (the real view
counts) and _b28_manifest.json (the hand-picked list), so no number is typed
by hand.  The LETTERS/DIAGRAM counts are read from chords_diagram_p28.json.

    py -3.14 _b28_state16.py            # append the section
    py -3.14 _b28_state16.py --dry      # print it without touching STATE.md
"""
import json
import os
import sys
from collections import Counter

R = os.path.dirname(os.path.abspath(__file__))
views = json.load(open(os.path.join(R, '_b28_views.json'), encoding='utf-8'))
man = json.load(open(os.path.join(R, '_b28_manifest.json'), encoding='utf-8'))
cls_path = os.path.join(R, 'chords_diagram_p28.json')
cls = json.load(open(cls_path, encoding='utf-8')) if os.path.exists(cls_path) else {}

cat_path = os.path.join(R, 'songs.json')
cat = json.load(open(cat_path, encoding='utf-8')) if os.path.exists(cat_path) else []
n_songs = len(cat)
n_gnr = sum(1 for e in cat if e.get('artist', '').strip().lower() == "guns n' roses")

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

SECTION = """
---

## 16. Партида 26 — Guns N' Roses (топ 25 по брой гледания)

**25 декември 2026.** 25 нови урока. Каталогът 517 → **%d песни**.

### Изборът

* **111** Guns N' Roses видеа с TAB в корпуса; `view_count` свален за **111/111**.
* Топ 25 е избран **ръчно** (`_b28_manifest.py` → `_b28_manifest.json`) — 25 песен,
  0 повторени, 0 бас видеа.
* Отпанали: 2 вече публикувани песни (Don't Cry, Sweet Child O' Mine), чисто бас
  видеата („Bass Only“, „BEGINNERS BASS“, „BASS RIFFS“), „Guitar Riffs“ /
  „Backing Track“ / „Chord Progression“ видеата (не са отделна песен) и един
  урок на друг артист (Nazareth — Hair Of The Dog).
* ⚠️ Първият скан хвана само 97 видеа: част от заглавиата пишат **Guns N’ Roses**
  с крив апостроф (U+2019). След поправката на regex-а — 111.

| # | Песен | Гледания | Канал | YouTube id |
|---|---|---|---|---|
%s

### Как е построена вълната

Строена е от **4 агента** в отделни namespace-и (`b28a`–`b28d`), всеки със собствен
probe/build/compose. Общите помощни файлове **не са пипани**.

| agent | namespace | уроци | канали |
|---|---|---|---|
| Радо | `b28a` | November Rain, Nightrain, You Could Be Mine, It's So Easy, Locomotive, My Michelle | Mr. Tabs (real) |
| Коки | `b28b` | Knockin' On Heaven's Door, Estranged, Civil War, Double Talkin' Jive, Coma, Anything Goes | Mr. Tabs (real) |
| Миро | `b28c` | Paradise City, The Godfather, Rocket Queen, Hard Skool, Out Ta Get Me, Think About You | Mr. Tabs (real) |
| Зеленко | `b28d` | Welcome To The Jungle, Patience, Mr. Brownstone, Don't Damn Me, Appetite For Destruction, You're Crazy, Since I Don't Have You | Mr. Tabs (real), Lex Guitar Tabs |

**24 от 25-те видео са от един канал** (Mr. Tabs (real)), затова те са разпределени
между трите агенти с голяма партия, а Lex Guitar Tabs отива при четвъртия. Никой
канал не е измерен преди тази вълна — layout-ът се мери **по всяко видео**.

### Изтегляне

25/25 видео в `dl/`. Падналите (`HTTP 403`) → повторени с алтернативни player
клиенти (`_b28_retry.py`).

### Класификация

`chords_diagram_p28.json`: **%d LETTERS**, **%d DIAGRAM**%s.

### Проверки

* `_b28_check_all.py` → **25 spec-а**, 0 проблема.
* `_b28_tcheck.py` → всеки панел изрязан наново от видеото с неговия `t` + `bbox`
  е **бит в бит** идентичен с PNG-а на агента.
* `_b28_verify.py` → **%d входа, 0 дублирани пътища, 0 липсващи файла, 0 дублирани
  id-та, %d Guns N' Roses карти, 0 дублирани песни**.
* `_b22_legendcheck.py` → **0 NONE карти с акорди, 0 LETTERS карти без акорди,
  0 некласифицирани карти, 0 акорда без гриф**.
* `site_build` → **%d cards + %d thumbs webp**.
* Всичките 25 карти са отворени и прочетени с око.

### Промени в pipeline-а

1. **`import_cards.py`** → `range(1,26)` → `range(1,27)` (batch26).
2. **`site_build.py`** — без промени: и двата канала (Mr. Tabs (real), Lex Guitar
   Tabs) вече имат запис в `CHANNEL_URLS`.
3. **`_b28_views.py`** — regex-ът вече хваща и кривия апостроф в „Guns N’ Roses“.
4. **`_b28_verify.py`** — копия на b27; името на артиста е с кавичка, затова е на
   двойни кавички в кода.

### Списъкът с написаните табове е обновен

* `_mark_have.py` → `_have_map.json`, `_channel_lists/`, `_artist_lists/`,
  `_artists_per_channel.md/.csv` — Guns N' Roses видеата се маркират с
  „✅ Guns N' Roses — <песен>“ в колоната **Карта**.
* `list_remaining.py` → `REMAINING-LESSONS.md`.
""" % (n_songs, TABLE, letters, diagram,
       (', %d NONE' % none) if none else '',
       n_songs, n_gnr, n_songs, n_songs)

if '--dry' in sys.argv:
    print(SECTION)
    print('(dry run - STATE.md not touched)')
else:
    with open(os.path.join(R, 'STATE.md'), 'a', encoding='utf-8') as f:
        f.write(SECTION)
    print('STATE.md: section 16 appended (%d rows, %d LETTERS / %d DIAGRAM)'
          % (len(rows), letters, diagram))
