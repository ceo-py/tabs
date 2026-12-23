# -*- coding: utf-8 -*-
"""Write section 14 of STATE.md (the Green Day top 25 wave) and append it.

The table of the 25 picks is generated from _b26_views.json (the real view
counts) and _b26_manifest.json (the hand-picked list), so no number is typed
by hand.

    py -3.14 _b26_state14.py
"""
import json
import os

R = os.path.dirname(os.path.abspath(__file__))
views = json.load(open(os.path.join(R, '_b26_views.json'), encoding='utf-8'))
man = json.load(open(os.path.join(R, '_b26_manifest.json'), encoding='utf-8'))

rows = []
for m in man:
    vid = m['id']
    v = views.get(vid, {}).get('views', 0)
    rows.append((v, m['song'], m['channel'], vid))
rows.sort(key=lambda r: -r[0])

lines = []
for i, (v, song, ch, vid) in enumerate(rows, 1):
    lines.append('| %d | %s | %s | %s | `%s` |'
                 % (i, song, format(v, ',').replace(',', ' '), ch, vid))
TABLE = '\n'.join(lines)

SECTION = """
---

## 14. Партида 24 — Green Day (топ 25 по брой гледания)

**23 декември 2026.** 25 нови урока. Каталогът 467 → **492 песни** (309 rock).

### Изборът

* **216** Green Day видеа с TAB от 36 канала (`_b26_views.py` → `_b26_green_day.json`);
  `view_count` свален за **216/216**.
* Топ 25 е избран **ръчно** (`_b26_manifest.py` → `_b26_manifest.json`) — 25 песен,
  0 повторени, 0 бас видеа.
* Отпанали: 10 вече публикувани Green Day песни, чисто бас видеата и
  „Top 10 …“ / „10 Iconic Riffs“ (не са една песен).

| # | Песен | Гледания | Канал | YouTube id |
|---|---|---|---|---|
%s

### Как е построена вълната

Строена е от **4 агента** в отделни namespace-и (`b26a`–`b26d`), всеки със собствен
probe/build/compose. Общите помощни файлове **не са пипани**.

| namespace | уроци | канали |
|---|---|---|
| `b26a` | Basket Case, Welcome To Paradise, She, Last Night On Earth, Bang Bang, Fire Ready Aim, Father Of All | Rock Factory, Dotti Brothers, Mike Atsushi, GuitarZero2Hero |
| `b26b` | Letterbomb, Waiting, Nice Guys Finish Last, Having A Blast, Burnout, Pulling Teeth | Steven Perrone, Eu Toco Punk Assim |
| `b26c` | 86, Bobby Sox, Paper Lanterns, No One Knows, 2000 Light Years Away, Going To Pasalacqua | Rockin Tabs, DadRock TABS |
| `b26d` | Jesus Of Suburbia, Brain Stew, Nuclear Family, Hitchin' A Ride, Longview, Dilemma | CWZ Guitar, Matt Ten, Yuuki Tsujimura, Eu Toco Punk Assim, Rockin Tabs |

11-те канала имат **11 различни layout-а** — всеки е измерван **по видео**, не по канал.

### Изтегляне

25/25 видео в `dl/`. Три паднаха с `HTTP 403` → повторени с алтернативни player
клиенти (`_b26_retry.py`): `Father Of All`, `2000 Light Years Away`, `Going To Pasalacqua`.
24 са 1920×1080, само `Brain Stew` е 1280×720. 0 колизии с наличните карти.

### Класификация

`chords_diagram_p26.json`: **4 LETTERS** (2000 Light Years Away, Brain Stew,
Going To Pasalacqua, Jesus Of Suburbia) и **21 DIAGRAM** (само TAB, без букви).
`chord_extract.py` → 269 форми в `chord_shapes.json`, **0 неразрешени**.

### Проверки

* `_b26_check_all.py` → **25 spec-а**. 5 от тях се маркират от хистограмата
  („dark edge column“ / „dark row“), но всичките са **лъжни сработвания** — 1-пикселни
  ръбове на страницата, червените вертикални бантери на `Bang Bang` и коса
  сива линия на `Going To Pasalacqua`. Картите са проверени с око.
* `_b26_verify.py` → **492 входа, 0 дублирани пътища, 0 липсващи файла, 0 дублирани
  id-та, 35 Green Day карти, 0 дублирани песни**.
* `_b22_legendcheck.py` → **0 NONE карти с акорди, 0 LETTERS карти без акорди,
  0 некласифицирани карти, 0 акорда без гриф**.
* `site_build` → **492 cards + 492 thumbs webp**, 81.2 MB, 0 счупени.
* Всичките 25 карти са отворени и прочетени с око — заглавието, каналът в
  subtitle-а, футърът, note-ът и панелите са на място.

### Поправки в тази партида

1. **`_b26_batch.py`** → записваше `artist: 'Nirvana'` (копия от b25) → `Green Day`.
2. **`_b26_fixbbox.py`** → `BUILD` сочеше към `b25a_build.py`… → `b26a_build.py`…
   (иначе `--build` пре-рендираше Nirvana карти); премахнат мъртвият клон
   `[sys.executable, '-m', 'b26_build', …] if False else`.
3. **`_b26_verify.py`** → търсеше дубликати само за артист „Nirvana“ → вече чете
   артиста от batch-а.
4. **`site_build.py`** → **+8 нови канала** в `CHANNEL_URLS` (иначе няма линк в сайта).
5. **`import_cards.py`** → `range(1,24)` → `range(1,25)` (batch24).
6. **`_b26_fixbbox.py`** → `--build` трябва да е в **едно** изпълнение: след
   пренаписването spec-ите вече са четни и второто пускане не намира промени,
   така че картите не биха се пре-рендирали.

### Списъкът с написаните табове е обновен

* `_mark_have.py` → `_have_map.json` (**3 376** маркирани видеа), `_channel_lists/`
  (113 файла), `_artist_lists/` (96 файла), `_artists_per_channel.md/.csv`.
  Green Day видеата са маркирани с „✅ Green Day — \<песен\>“ в колоната **Карта**.
* `list_remaining.py` → `REMAINING-LESSONS.md` (остават 214 от 606 GZ2H урока).
* **Green Day е на второ място по покритието** — 210 от 1 049 видеа в корпуса.

### Отворени въпроси

* 🟡 21 от 25-те карти са **DIAGRAM** — видеата наистина показват само TAB/номенклатура,
  без букви. Легендата за тях е празна, но картата си струва.
* 🟡 `Father Of All` — слаб силует на китарата минава през TAB-а на всеки кадр;
  избраните два най-чисти кадра го оставят като мек сянка.
* 🟡 `Going To Pasalacqua` — първият панел реже първата буква на „In Standard Tuning,
  live version is in E♭“; текстът е частично извън рамката на самия лист.
* 🟡 `Jesus Of Suburbia` — картата е 1400×4294 (8 панела, за да покаже 16-те акорда);
  по-висока от обичайните, но front-end-ът я мащабира по ширина.
* 🟡 `Bang Bang` — outro-то на видеото (t≈1830–1856) е **друга песен**
  („Time of Your Life“, `Em D Cadd9 G`) → изрично използвано.
""" % TABLE

with open(os.path.join(R, 'STATE.md'), 'a', encoding='utf-8') as f:
    f.write(SECTION)

print('STATE.md: section 14 appended (%d rows)' % len(rows))
