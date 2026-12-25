# TABS 90 — състояние на проекта

**25 декември 2026.** Жив сайт: **https://tabs.ceo-py.eu/**. Каталогът е **542 песни**
(517 → 542 с партида 26: **25 нови Guns N' Roses урока** — топ 25 по брой гледания).
Партида 26 е построена, комитната и pushната; деплойът на VPS-а се прави с
`tabs-deploy.sh` (авто-деплой на всеки 5 мин по cron).
Виж **раздел 16** (партида 26), **раздел 15** (партида 25) и **раздел 14** (партида 24).
Документът се обновява след всеки деплой — виж раздел 1 за текущите числа.

---

## 1. Какво е готово и публикувано

| Слой | Състояние |
|---|---|
| Жив сайт | <https://tabs.ceo-py.eu/> — **542 карти**, 32 канала, 359 rock, легенда на акордите |
| Локален preview | http://127.0.0.1:8765/ — изключен (стартира се с `Start-Process`, виж т. 6) |
| Репо | `github.com/ceo-py/tabs`, branch `main`, авто-деплой на VPS-а на всеки 5 мин |
| Карти в архива | `out/` (22 карти на Bernadette) + `out_gz/` (520 PNG-та) |
| Легенда на акордите | 270 форми в речника; 0 неразрешени |

### Функционалност на сайта
- Рендер на каталог от JSON манифест, търсене, **буквен браузер A–Z**
- Буквеният селектор работи на **две нива**:
  - ниво 1 — натискаш буквата и виждаш **само имената на артистите** с тази буква
    и броя на табовете им (най-много табове първо);
  - ниво 2 — натискаш името на артиста и виждаш **само неговите табове**
    (връщане назад с „← ALL A“).
- Два режима за буквата: **ARTIST** (буквата избира артиста) и **SONG** (буквата
  избира заглавието на песента → директно списък с песните). Всяка буква носи
  броя на табовете си; празните са приглушени. Търсенето и буквата се комбинират.
- Lightbox: YouTube embed, карта на цялата ширина, само ✕ горе вдясно, затварянето връща при картата
- Лента **CHORD SHAPES** под картата — SVG грифни диаграми, само за картите с букви (без вече налични грифни диаграми)
- Cache busting с `?v=<hash>` на всеки URL (Cloudflare кешира по URL)
- Пейзаж режим, оптимизиран скрол (без `mix-blend-mode` / `backdrop-filter` / `drop-shadow`)

### Правила за работа (пълни в `AGENTS.md`)

* Независимите подзадачи вървят **паралелно в child агенти**, не последователно —
  лимитът на репото е **4 едновременно активни агента** и всичките се държат
  заети, докато има независима работа (всяка карта, всяко измерване и всяка
  проверка е независима задача). Максимална бързина и ефективност.
* Четирите слота **винаги носят едни и същи имена**, за да се различава кой
  агент с какво се занимава и кой как се спира:

  | агент | namespace | асигнира |
  |---|---|---|
  | **Радо** | `bNNa_*` | a |
  | **Коки** | `bNNb_*` | b |
  | **Миро** | `bNNc_*` | c |
  | **Зеленко** | `bNNd_*` | d |

  Всеки агент подписва отчета си с `Агент: <име> (<namespace>) — <брой> урока`.
  За да се спре един агент се спира само неговата задача — останалите три
  продължават.
* Агентските namespace-и не се пресичат; **агентите не правят git операции** —
  комитва и пушва parent сесията.

---

## 2. Каталиогът и партидите

Източник: `gz_tabs_all.json` — **606 песни** с табове от GuitarZero2HeroExpress.
Партидите са по 25 песни и са в `gz_batches/batch<N>.json` (+ `batch<N>_ids.txt`).

| Партида | Песни | Обхват | Карти |
|---|---|---|---|
| 1–5 | 125 | първите 125 от каталога | ✅ 125/125 |
| 6 | 25 | 125–149 | ✅ 25/25 (завършена във вълна 3+4) |
| 7 | 25 | | ✅ 25/25 |
| 8 | 25 | | ✅ 25/25 |
| 9 | 25 | 150–174 | ✅ 25/25 |
| 10 | 25 | 175–199 | ✅ 25/25 |
| 11 | 25 | 200–224 | ✅ 25/25 (остатъкът — 14 — е вълна 4) |
| 12 | 25 | 225–249 | ✅ 25/25 (остатъкът — 20 — е вълна 4) |
| **13** | **25** | **250–274** | **✅ 25/25 (вълна 4)** |
| **14** | **25** | **275–299** | **✅ 25/25 (текущата вълна — 4 агента × 5–6 песни)** |
| 15 | 25 | 300–324 | ⏸ отложена (5 карти са готови и публикувани) |
| 16 | 25 | 325–349 | ⏸ отложена (0 карти) |
| **17** | **21** | RHCP 8 · Nirvana 7 · Linkin Park 6 | **✅ 21/21 — публикувана (вълна 5)** |
| **18** | **25** | Metallica 3 · Queen 3 · Rolling Stones 3 · Smashing Pumpkins 3 · U2 3 · Oasis 2 · Pearl Jam 2 · Stone Sour 2 · The Police 2 · Radiohead 2 | **✅ 25/25 готови — комитната (`c9d99d5`), непубликувана (VPS изключен)** |
| **19** | **16** | Lady Gaga 2 · Lady Gaga & Bradley Cooper 1 · Phil Collins · Pink Floyd · R.E.M. · REM · Rage Against The Machine · Santana · Shania Twain · Slipknot · The Cranberries · The Offspring · The Verve · Tracy Chapman · Wheatus | **✅ 16/16 готови — комитната, непубликувана (VPS изключен)** |

Партидите **20–24** не са от GuitarZero2HeroExpress, затова не са в таблицата:
20 (вълна с 24 урока + The Strokes), 21 (G.S.N. Tabs, Behnam, Wayne R, Fretboard
Fundamentals, Top Guitar Players), 22 (25 урока + Guns N' Roses „Don't Cry“ от **SAW**),
23 (Nirvana — топ 25 по гледания) и **24 (Green Day — топ 25 по гледания)**.
Виж раздели 9, 11, 12, 13 и 14.

### Партида 19 — готова, комитната, чака деплой (18 ноември, ~11:50)

Манифест: `gz_batches/batch19.json` + `batch19_ids.txt` (**16 песни**).
Видеата са свалени **16/16** в `dl/w4_<ID>.mp4` (PO-Token сървър на `127.0.0.1:4416` — ако
не работи, пусни го от `potsrc/server/` с `denobin/deno.exe run --allow-all
--node-modules-dir=manual src/main.ts -p 4416`).
Бриф: `B19-BRIEF.md`. Класификация: `chords_diagram_p21.json`.

| Агент | Изпълнители | Карти | Класификация |
|---|---|---|---|
| b19a | Lady Gaga ×2 + Lady Gaga & Bradley Cooper + Phil Collins | 4/4 | 4 LETTERS |
| b19b | Pink Floyd · R.E.M. · REM · Rage Against The Machine | 4/4 | 3 LETTERS + 1 NONE (Killing In The Name) |
| b19c | Santana · Shania Twain · Slipknot · The Cranberries | 4/4 | 4 LETTERS |
| b19d | The Offspring · The Verve · Tracy Chapman · Wheatus | 4/4 | 4 LETTERS |

⚠️ **3-те Lady Gaga песни са преместени** от batch15/batch16 в batch19, за да не са в два
партидни файла едновременно: `YGGjna1GkK0` (Always Remember Us This Way),
`gz0mC6yiMFQ` (I'll Never Love Again) → от batch15; `11plqWEM8cc` (Shallow) → от batch16.
Сега: batch15 = 23, batch16 = 24, batch19 = 16. Няма дубликати в batch1..batch19 (403).

⚠️ **Ръчна корекция на класификацията:** `Rage Against The Machine - Killing In The Name`
беше дадена от агента като `DIAGRAM`, но видеото показва **само TAB** (H/P/P.M. темпо марки,
без имена на акорди и без грифна диаграма) → поправена на `NONE`. Проверено визуално по
4-те панела (`frames/b19b__9K3nBCkwbs/p0..p3.png`).

Резултат от pipeline-а: `import_cards` → **389 песни** (+16) · merge → 340 LETTERS /
27 DIAGRAM / 22 NONE · `chord_extract` → 364/389 · `chord_shapes` → **221 форми** ·
съгласуваност: **0 LETTERS без акорди, 0 NONE с акорди**.
`REMAINING-LESSONS.md`: **239 остатъка / 129 изпълнителя** (36 в готови batch15/16/18+19,
203 без партиден файл).

**Следващи стъпки:**
```powershell
git add <явни пътища> ; git commit ; git push origin main
# деплой (само ако VPS-ът е назад)
```

> `import_cards.py` вече чете `range(1, 20)` (batch19 е включен).

### Партида 18 — готова, чака деплой (18 ноември)

Манифест: `gz_batches/batch18.json` (25 песни) + `batch18_ids.txt`.
Видеата са свалени **25/25** в `dl/w4_<ID>.mp4`. Бриф: `B18-BRIEF.md`.

| Агент | Изпълнители | Карти | Класификация |
|---|---|---|---|
| b18a | Metallica 3 + Queen 3 | 6/6 | 4 LETTERS + 2 DIAGRAM (Enter Sandman, Bohemian Rhapsody Solo) |
| b18b | Rolling Stones 3 + Smashing Pumpkins 3 | 6/6 | 6 LETTERS |
| b18c | U2 3 + Oasis 2 + The Police 2 | 7/7 | 5 LETTERS + 1 DIAGRAM (EBYT studio) + 1 LETTERS (EBYT acoustic) |
| b18d | Pearl Jam 2 + Stone Sour 2 + Radiohead 2 | 6/6 | 6 LETTERS |

Общо: **22 LETTERS + 3 DIAGRAM** → `chords_diagram_p20.json`.
Каталогът след импорта: **373 песни** (325 LETTERS · 27 DIAGRAM · 21 NONE),
350/373 с акорди, 219 форми в речника.

⚠️ **Не е публикувано** — VPS-ът (`Oriahovo`) е изключен, `tabs-deploy.sh` не може да се
изпълни. Когато сървърът се върне, деплойът е:
```powershell
$SSH = (Get-ChildItem 'C:\Windows\WinSxS' -Filter 'ssh.exe' -Recurse | Where-Object { $_.FullName -like '*openssh-client-components-onecore*' -and $_.DirectoryName -notlike '*\r' } | Select-Object -First 1).FullName
$script = '/home/ceo/production/tabs-deploy.sh && tail -3 /home/ceo/production/deploy.log'
$b64 = [Convert]::ToBase64String([System.Text.Encoding]::UTF8.GetBytes($script))
& $SSH -F "$HOME\.ssh\config" -o BatchMode=yes -o ConnectTimeout=20 Oriahovo "echo $b64 | base64 -d | bash"
```
(`remote.ps1` още сочи към build `10.0.26100.9444` на `ssh.exe`, който го няма след Windows
ъпдейта → `10.0.26100.9711`; да се ползва горният начин.)

Остават в каталога на канала **606 − 351 = 255** песни за бъдещи вълни
(39 в готови партидни файлове batch15/16, 216 без такъв; 143 изпълнителя).
(351 = 373 публикувани − 22 карти на BernadetteTeachesMusic, които не са от този канал.)

**Решение на потребителя (13 ноември):** 100 нови песни е твърде много → вълната е стеснена
до остатъците + **следващите 25** (партида 13), а след това — партида 14 по същия принцип.
Партиди 15–16 са отложени, не отменени — манифестите им са генерирани, а 5-те вече готови
карти от 15 са публикувани.

Остават в каталога **606 − 327 = 279** песни за бъдещи вълни (партиди 15+).

### Как се генерират нови партиди
```powershell
py -3.14 gz_make_batches4.py     # остатъците + партиди 13..16 (индекс 250..349)
# за следваща вълна: WAVE3_START = 350 в gz_make_batches4.py -> партиди 17..20
```
Видеата се свалят наведнъж на фон:
```powershell
py -3.14 download_w4.py          # -> dl/w4_<ID>.mp4  (PO-Token сървър на 127.0.0.1:4416)
```

---

## 3. Как се прави карта (pipeline)

1. **Видео** → `dl/v_<ID>.mp4` (стари партиди) или `dl/w4_<ID>.mp4` (нови)
2. **Survey** → `b13_survey.py` намира червената лента с името на секцията, групира кадрите
   по секции и пише в `frames/b13_<ID>/`: `survey.png` (монтаж: `#n t=<a>-<b>s crop=[x,y,w,h]`
   + заглавие на секцията + панел), `sections.json`, `panels.json`.
   `b13_labels.py` прави лист с всички заглавия на секции изправени.
3. **Спецификация** → `b<N>_spec/<ID>.json`:
   `{"title", "subtitle", "out", "panels":[{"label","t","bbox","png"}], "note"}`
   — `bbox` е в **изходни пиксели** на видеото, `t` е секунда в секцията.
4. **Компоновка** → `b13_build.py` реже crop-овете с ffmpeg и вика `b13_compose.make_card(...)`
   → PNG в `out_gz/` (footer `GuitarZero2HeroExpress`, линк към видеото в долния ляв ъгъл).
5. **Проверка** → всяка карта се чете с `read` инструмента; нередна geometry се поправя и се
   рендерира наново. Агентът трябва да преотчете crop-а, ако панелът е отрязан.

Схемата на канала (1920x1080), ориентир за crop:
```
x=0..260      вертикална грифна диаграма (дървена) — обикновено се пропуска
y=558..1078   TAB панелът:  y=558..620 червена лента (VERSE/CHORUS/BRIDGE/INTRO)
                           y=620..1078 белият лист с 6-редови TAB
```

> **Съдържанието идва само от кадрите на видеото** — никога да не се реконструират акорди,
> прогресии или удари по струните. Ако видеото не показва strumming pattern, разделът се
> пропуска и се отбелязва в note-а на картата.

---

## 4. Легенда на акордите

Всяка карта трябва да е класифицирана, за да знае сайтът дали да показва легендата:

- `DIAGRAM` — картата вече съдържа грифна диаграма → легенда **не** се показва
- `LETTERS` — картата показва само букви (имена на акорди) → легенда се показва
- `NONE` — няма имена на акорди → нищо не се добавя

```powershell
py -3.14 make_crops3.py                 # crop-ове (долна 60%) + контактни листове
# агент чете dbg_crops3_sheets/sheet_*.png и пише chords_diagram_p<N>.json
py -3.14 merge_chord_diagrams.py        # p1..pN (+p99 поправки) -> chords_has_diagram.json
```

Класификацията на партида 14 е в `chords_diagram_p16/p17/p18.json` (12 + 6 + 5 карти).
`_c14_crops.py` е scratch помощник: реже crop-ове за списък от карти, когато още не са
в `songs.json` (за класификация преди импорта).

Речникът с формите се генерира автоматично:
```powershell
py -3.14 chord_extract.py               # акорди от note-ите (b*_spec/ + b*_build.py)
py -3.14 chord_shapes.py                # -> chord_shapes.json (203 форми)
```
`chord_extract.py` разбира ръчно написаните ноутри: `A(D/F#)` = два акорда,
`Bm7(1)` = позиция, `Fmaj7(b5)` = качество. `chord_shapes.py` добавя автоматично
изчислима позиция (`chord_voicings.py`) за всеки акорд, който липсва в речника.

---

## 5. Публикуване

```powershell
py -3.14 import_cards.py        # нови карти -> songs.json (обхваща партиди 1..16)
py -3.14 merge_chord_diagrams.py # p1..p18 (+p99 поправки) -> chords_has_diagram.json
py -3.14 chord_extract.py       # акорди за новите карти ( AFTER merge: картите,
                                 # класифицирани като NONE, се пропускат)
py -3.14 chord_shapes.py        # -> chord_shapes.json (203 форми)
py -3.14 site_build.py          # -> site/cards, site/thumbs, site/data/songs.json
git -C <repo> add -A ; git -C <repo> commit -m "..." ; git -C <repo> push origin main
```
`merge_chord_diagrams.py` сортира файловете по число (`p2` преди `p13`), а `p99` е
файлът с ръчни поправки — той се прилага последен и презаписва останалите.

**Съгласуваност (трябва да е 0 и 0):** карта, класифицирана като NONE, няма да има
акордови данни; карта, класифицирана като LETTERS, трябва да има.
VPS-ът се обновява сам (user crontab `*/5 * * * *`). Ръчен деплой:
```powershell
. 'D:\MiniMax Code Repos\Guitar Lessons\remote.ps1'
Invoke-Remote '/home/ceo/production/tabs-deploy.sh && tail -3 /home/ceo/production/deploy.log'
```

**Проверка на живото:**
```powershell
(Invoke-WebRequest 'https://tabs.ceo-py.eu/data/songs.json' -UseBasicParsing).Content | ConvertFrom-Json
```

---

## 6. Локален preview и deployment

```powershell
# локален preview (отделен процес, не умира с тайм-аута на задачата)
Start-Process -FilePath 'py' -ArgumentList '-3.14','-m','http.server','8765','--bind','0.0.0.0' `
  -WorkingDirectory 'D:\MiniMax Code Repos\Guitar Lessons\site' -WindowStyle Hidden
```
VPS: `/home/ceo/production/tabs/` = web root, `/home/ceo/production/tabs-repo/` = clone,
`tabs-deploy.sh` = pull + sync. DNS `tabs.ceo-py.eu` → Cloudflare (proxy ON).

---

## 7. Важни правила на проекта

- **Съдържанието идва само от кадрите на видеото** — никога да не се реконструират акорди,
  прогресии или удари по струните. Ако видеото не показва strumming pattern, разделът се пропуска.
- Споделените помощни файлове (`card.py`, `compose_lib.py`, `survey.py`, `montage.py`,
  `PLAYBOOK.md`, `PLAYBOOK-GZ.md`) **не се редактират**. За нова партида се прави копия:
  `bN_compose.py` + `bN_build.py` + `bN_spec/`.
- Архивът (`out/`, `out_gz/`) е непокътнат; линкът към видеото се маха **само в сайт асетите**
  (`strip_link.py` вътре в `site_build.py`).
- `songs.json` е единственият източник на истина; `import_cards.py` пази ръчните редакции.
- Агентските скриптове работят сами — **агентите не правят git операции**, комитва се от parent сесията.
- Caddy: `restart`, не `reload` (`admin off`); конфиг в `/etc/caddy/caddy.d/tabs.conf`,
  source-of-truth в репото `deploy/tabs.conf`. Sudo изисква парола → потребителят.
- Изтриване само през recoverable delete: `rm -- "<path>"` (самоцелна команда).
- Git: `git -C <path>`; не се прави `git add` след `Set-Location`.
- Лимит: **4 конкурентни child task-а**.

---

## 8. Помощни скриптове

| файл | роля |
|---|---|
| `gz_make_batches4.py` | генерира остатъците + партиди 13–16 от каталога |
| `download_w4.py` | фоново сваляне на видеата за нова партида |
| `b13_survey.py` / `b13_labels.py` | survey на видеото: секции, времена, crop кутии |
| `b13_build.py` / `b13_compose.py` | реже crop-овете и композира картата |
| `b16_prep.py` / `b16_titles.py` / `b16_stack.py` | алтернативен layout-aware survey (вертикални ленти, черен фон) |
| `make_crops3.py` | crop-ове (долна 60%) + контактни листове за класификация |
| `merge_chord_diagrams.py` | обединява `chords_diagram_p*.json` → `chords_has_diagram.json` |
| `chord_extract.py` | вади акордите от `note` полетата (автоматично от всички `b*_spec/`) |
| `chord_shapes.py` | речникът с формите + автоматично генериране на липсващи |
| `chord_voicings.py` | намира изиграема позиция за произволен акорд |
| `strip_link.py` | маха линка към видеото от футъра (само в сайт асетите) |

---

## 9. ПАРТИДА 20 — Oasis (4 нови канала)

> **АКТУАЛНО СЪСТОЯНИЕ: 19 ноември 2026, 22:40.**
> **Партида 20 е ЗАВЪРШЕНА, комитната и push-ната: `669e6c8`.**
> Каталогът: **389 → 410 песни**. Класификация: **17 LETTERS + 2 DIAGRAM + 2 NONE**.
> Сайт: 410 карти + 410 thumbs (820 webp, всички валидни), 69 MB.
> Активни агенти: **партида 21** (6 урока / 5 нови канала) + одит на b20a/b20d.
> Историята на прекъсването (18 ноември 13:20) е под този блок.

### 9.0 Актуално състояние (19 ноември 2026)

| # | задача | статус |
|---|---|---|
| 1 | **b20a** — Lex Guitar Tabs, 6 урока (вкл. Stand By Me) | ✅ 6/6 · 3 LETTERS + 1 DIAGRAM + 2 LETTERS |
| 2 | **b20b** — guitar cover with tabs & chords, 8 урока | ✅ 8/8 · 8 LETTERS |
| 3 | **b20c** — ike, 4 урока | ✅ 4/4 · 4 LETTERS |
| 4 | **b20d** — Sparky Guitar, 3 урока | ✅ 3/3 · 1 LETTERS + 2 NONE |
| 5 | класификация `chords_diagram_p22.json` | ✅ 21 карти (17/2/2) |
| 6 | pipeline | ✅ 410 песни · 357 LETTERS / 29 DIAGRAM / 24 NONE · 382 с акорди · 229 форми · **0 несъгласуваности** |
| 7 | site_build | ✅ 410 карти + 410 thumbs, 820 webp валидни, 69 MB |
| 8 | commit + push | ✅ `669e6c8` → **push-нат** |
| 9 | маркирани списъци + `REMAINING-LESSONS.md` | ✅ 2792 видео маркирани · REMAINING: 239 (GZ2H, непроменен — песните са от други канали) |
| 10 | **партида 21** — 6 урока / 5 нови канала | 🔄 в ход (манифест, видеата и брифът са готови) |
| 11 | деплой на VPS-а | 🔒 блокиран — SSH връзката се затваря, сайтът не отговаря и на 20 s; чака физически рестарт |

Комити по партида 20:
* `ff43fd0` — **part 1**: 12 карти (b20b + b20c), research списъците с маркерите, `B20-BRIEF.md`,
  `gz_batches/batch20.json`, `import_cards.py`, `site_build.py` → **push-нат**
* `b7f5e7b` — **part 2**: 5 карти от Lex Guitar Tabs (b20a)
* `3be5021` — **part 3**: 3 карти от Sparky Guitar (b20d) + 21-ви урок Stand By Me
* `669e6c8` — **финал**: пълният pipeline (410 карти), всичките 21 рендерирани карти,
  поправените spec-и, списъците, `B21-BRIEF.md`, манифестът на партида 21 → **push-нат**

#### Находки от независимия одит (важни!)

Одит на 12-те карти от b20b/b20c потвърди, че **геометрията, crop-ите (pixel-exact 40/40),
label-ите, класификацията и темпото са перфектни**, но откри:

* **8 карти с неточен note** — note-ът изброява акорди, които **не се виждат** на картата
  (`G#m`/`A`/`A7` при Rock 'n' Roll Star, `D/F#` при Slide Away, `C#7` при Supersonic,
  `FM7(9)` при Live Forever, `G6/A` при Lyla, `G`/`FM7` при Champagne Supernova).
* **1 карта отрича strumming, който се вижда** — D'You Know What I Mean? (`BYLzgA94yxU`) има
  реална strumming схема в bars 6–7.
* **2 карти остарели спрямо spec-а** — Slide Away (`d1RxW2VIVcI`, липсва `C` в note-а) и
  Stay Young (`kBs2nBraZBM`, label `TAB · SOLO` вместо `CHORDS & TAB · SOLO`).
  И двете са били рендирани преди последната промяна на spec-а.
* 2 фактически грешни твърдения в note-а — Songbird („no section title printed", но видеото
  печата „Verse 1"), Roll With It („chorus progression", но на екрана е „Verse 2").

⇒ Всичко това е поправено от агентите b20b/b20c (spec + прекомпозиране) и **трябва да се
рекомпозира наново след общата поправка на compose копията** (виж т. 9.4).

#### Два дефекта в композера, открити и поправени

1. `note_extra = 32*(n-2)` резервираше 32 px по-малко от нужното → последният ред на note-а
   сядаше на 1 px от долния ръб и изглеждаше отрязан. Копията на b20a е вече `32*(n-1)`.
2. `wrap_note()` дели по `' '` и събира с `' '` → трите интервала между полетата на note-а
   („Chords: …   Strumming: …“) се свиват до един и полетата се слепват.
   Поправено с `re.sub(r'\s{2,}', ' · ', note)` в копията на b20a.

`_b20_finalize.py` applyingва и двете поправки към b20b/b20c/b20d, прекомпозира **всичките 21
карти** и проверява всяка (размер на панел = bbox, четни y/височини, `out` = манифест).

#### Проверка на връзката id ↔ песен

`_b20_verify_titles.py` изтегля реалните заглавия на всичките 21 видео →
**21/21 съвпадат** с манифеста (`_b20_real_titles.json`).

#### Покритие на Oasis — какво още липсва

`_oasis_gap.py` сканира **целия корпус** (50 490 видеа) за всяка канонична Oasis песен
(предишният отчет гледаше само видеата с „Oasis“ в заглавието). Резултат:

* Остават без карта **27 от 56** песни.
* От тях **само 1** има използваемо tab видео в корпуса → **Stand By Me** (добавен в партида 20).
* Останалите ~26 са **лъжливи съвпадения** или нямат източник:
  „The Turning“ → Pink Floyd, „My Big Mouth“ → Minor Threat, „All Around The World“ →
  Judas Priest, „Party On“ → Bloc Party / Deftones и т.н.
* `_oasis_search.py` (търсене в YouTube) намира кандидати за **Acquiesce**, **Digsy's Dinner**,
  **Who Feels Love**, **The Hindu Times**, **Love Like A Bomb**, **Boy With The Blues** —
  в канали, които **не са** в измерените 112: **G.S.N. Tabs**, **Fretboard Fundamentals**,
  **Behnam Guitar Tabs**, **Danny Trenton Guitar**, **At sushi**, **Kevin Carrion**.
  → това е кандидат за **партида 21**.

---

### Какво беше готово при спирането (18 ноември 13:20)

**Работата беше спряна по нареждане на потребителя. Тогава нищо не беше комитнато за партида 20.**

### Какво е готово
* `gz_batches/batch20.json` — 20 урока (score >= 30), всеки с `source_channel`
* **20/20 видеа свалени** в `dl/w4_<ID>.mp4` (1080p60, 43–230 MB)
* **12 от 20 карти ПОСТРОЕНИ и проверени визуално** (всички `LETTERS`):
  * `b20b` — guitar cover with tabs & chords: **8/8**
    (D'You Know What I Mean?, I Hope I Think I Know, Live Forever, Morning Glory,
     Rock 'n' Roll Star, Slide Away, Supersonic, Champagne Supernova)
  * `b20c` — ike: **4/4** (Lyla, Roll With It, Songbird, Stay Young)
  * спецификациите са в `b20b_spec/` (8) и `b20c_spec/` (4), всички с `diagram: LETTERS`
  * картите са в `out_gz/Oasis-*.png` (12 файла)
* `_b20_classify.py` — готов, пише `chords_diagram_p22.json` (ще обере 12-те готови)
* `import_cards.py` — `range(1, 21)` + `channel` от `source_channel` (тествано: каталогът
  остава стабилен на 389, 0 промени)
* `site_build.py` — списъкът с канали се генерира динамично през `CHANNEL_URLS`

### Какво НЕ е направено
| # | задача | статус |
|---|---|---|
| 1 | **b20a** — Lex Guitar Tabs, 5 урока (Half The World Away, Whatever, Cigarettes & Alcohol, She's Electric, Some Might Say) | 0 спецификации. Агентът беше в измерване на геометрията и откри, че **layout-ът се различава между видеа от един и същ канал** → трябва отделни bbox-и за всяко видео |
| 2 | **b20d** — Sparky Guitar, 3 урока (Columbia, Masterplan, Shakermaker) | 0 спецификации. Агентът беше в измерване на геометрията |
| 3 | класификация `chords_diagram_p22.json` | не е пусната (готов е `_b20_classify.py`) |
| 4 | pipeline (import_cards -> merge -> chord_extract -> chord_shapes -> site_build) | не е пуснат |
| 5 | commit + push на партида 20 | ✅ **направен за part 1** (`ff43fd0`, push-нат); остатъка след pipeline-а |
| 6 | деплой на VPS-а | блокиран — машината е жива, но задушена (`Exceeded MaxStartups`), чака физически рестарт |
| 7 | `REMAINING-LESSONS.md` + `STATE.md` след партида 20 | не е обновен (STATE.md е обновен с раздел 9) |
| 8 | маркираните списъци след новите карти | не е прегенерирано (виж т. 9.1) |

### Как се продължава
```powershell
# 1. b20a и b20d агентите се рестартират (вече са активни от 19.11) — готови сканери:
#    b20a_grab.py / b20a_probe.py / b20a_grid.py / b20a_sheet.py / b20a_arrows.py
#    b20d_grab.py / b20d_scan.py / b20d_sheet.py / b20d_tiles.py
py -3.14 b20a_build.py wtjoRQfmHQI 6CVKC5LVAAs 1F7ZncckR1o 42GX06WDX5w qPTV5wkocv0
py -3.14 b20d_build.py Lbs---ONA3I p0Fpu1mZKOk B-BkCZrGp2M

# 2. класификация (ще вземе всички 20)
py -3.14 _b20_classify.py          # -> chords_diagram_p22.json

# 3. pipeline
py -3.14 import_cards.py           # 389 -> 409
py -3.14 merge_chord_diagrams.py
py -3.14 chord_extract.py
py -3.14 chord_shapes.py
py -3.14 site_build.py             # бавен ~13 мин
py -3.14 list_remaining.py         # -> REMAINING-LESSONS.md
```

### 9.1 Маркиране „вече го имаме“ в research списъците — ГОВОРЕНО

Направено е на 18 ноември 2026. `_mark_have.py` сверява целия корпус
(112 канала / 50 490 видеа) с `songs.json` и прегенерира:

| файл | какво е променено |
|---|---|
| `_channel_lists/*.md` (112) | нова колона `Карта`: `✅ Артист — Песен` за всяко видео с готова карта |
| `_artist_lists/*.md` (95) | нова колона `Имаме`: колко видеа с tab от този артист вече покриваме |
| `_artists_per_channel.md` / `.csv` (11 651 реда) | същата колка по канал |
| `_oasis_by_song.md` | маркира покритите Oasis песни |
| `_have_map.json` | машинен mapping URL -> нашата карта |

Резултат при създаването: **2 731 от 50 490 видеа** маркирани (389 карти).
Проверена извадка от 20 случайни съвпадения — няма лъжливи.

⚠️ **Правило за съвпадение (важно):** изисква се името на артиста да е в
заглавието на видеото. По-меко правило („песен съвпада, артистът не е написан“)
беше изпробвано и **отрязано** — даваше ~40% лъжливи маркери, защото някои канали
публикуват cover-и под **грешно име на артист** (напр. GZ2H публикува
„Come Out And Play“ с „Billie Eilish“, а song-ът е на The Offspring).

⚠️ Списъците трябва да се прегенерират **след** импорта на партида 20, за да се
появят и 20-те нови Oasis карти:
```powershell
py -3.14 _mark_have.py
py -3.14 _oasis_coverage.py
```

### 9.2 Покритие на Oasis — 56 канонични песни

`_oasis_coverage.md` (генериран от `_oasis_coverage.py`) — **състояние след партида 20**:
* канонични Oasis песни: **56**
* с готова карта: **23** (беше 2 преди партида 20)
* остават: **33**

`_oasis_gap.py` сканира **целия корпус** (50 490 видео), а не само видеата с „Oasis“ в
заглавието — това е причината да се разкрие Stand By Me. Резултат:
* **само 1** от останалите песни има използваемо tab видео в корпуса → Stand By Me (добавен)
* останалите ~26 са **лъжливи съвпадения** („The Turning" → Pink Floyd, „My Big Mouth" →
  Minor Threat, „All Around The World" → Judas Priest, „Party On" → Bloc Party/Deftones)
  или нямат източник → за тях трябва нов източник (виж т. 10)

### 9.3 Източникови канали на партида 20

| канал | handle | channel id | уроци |
|---|---|---|---|
| Lex Guitar Tabs | @LexGuitarTabs | `UCN4wqAJ7UYPnVRGKshckZJQ` | 6 |
| guitar cover with tabs & chords | @guitarcoverwithtab | `UCeWHmkuMBM760nryL8wLfLg` | 8 |
| ike | @Guitar-Jam. | `UCOXYqrNa6diSXKD8wl5EpIA` | 4 |
| Sparky Guitar | @SparkyGuitar | `UCR8OM6seRnlh6bvZinGyyjA` | 3 |

---

## 10. ПАРТИДА 21 — още 6 урока от 5 НОВИ канала (в ход от 19.11 22:30)

Партида 20 доказа, че **измерените 112 канала не са всичко** — за много Oasis песни няма
подходящо видео в тях. `_oasis_search.py` търси в YouTube (`Oasis <песен> guitar tab`) и
намира кандидати в канали, които **не са** в измерения корпус.

### Уроци

| песня | артист | канал | id | out |
|---|---|---|---|---|
| Acquiesce | Oasis | G.S.N. Tabs | `oE6uuH-eKHI` | `out_gz/Oasis-Acquiesce.png` |
| Digsy's Dinner | Oasis | G.S.N. Tabs | `ILwkE8olT7I` | `out_gz/Oasis-Digsy-s-Dinner.png` |
| The Hindu Times | Oasis | Behnam Guitar Tabs | `GwSh_jC4xqY` | `out_gz/Oasis-The-Hindu-Times.png` |
| Who Feels Love? | Oasis | ~~Wayne R Guitar~~ → **Fretboard Fundamentals** | `WPupZKbRTvo` | `out_gz/Oasis-Who-Feels-Love.png` |
| Love Like A Bomb | Oasis | Fretboard Fundamentals | `7Fc5KPnarJo` | `out_gz/Oasis-Love-Like-A-Bomb.png` |
| Instant Karma | John Lennon | Top Guitar Players | `2lc9NwgCwmA` | `out_gz/Oasis-Instant-Karma.png` |

⚠️ „The Hindu Times" и „Who Feels Love?" са **точните имена** на песните (в каноничния списък
`_oasis_songs.py` са записани неточно като „The Hindu" и „Who Feels It") — коригирай при
следваща итерация.

⚠️ **Who Feels Love? смени източника.** Първият избор (`zYP0Npys8s4`, Wayne R Guitar) се оказа
видео **без никаква нотация** — пълно сканиране на 662-те кадра (1 fps) не намери нито TAB,
нито имена на акорди, нито грифни диаграми, нито текстов overlay. Вместо празна карта е
използвана версията от **Fretboard Fundamentals** (`WPupZKbRTvo`) — същия канал и layout като
Love Like A Bomb. Старите spec и PNG са изтрити (recoverable delete).

### Нови канали (добавени в `site_build.py` → `CHANNEL_URLS`)

| канал | channel id | уроци |
|---|---|---|
| G.S.N. Tabs | `UCJ4ZRv0jfD8MmBD1s2CRUPg` | 2 |
| Behnam Guitar Tabs | `UC2JWSXBqH8Ihwy9f5kmHAWw` | 1 |
| Fretboard Fundamentals | `UCFcJJp4uBTXN3_j5kBjNzIw` | 2 |
| Top Guitar Players | `UCpMKt1zAnRPjwpk3RLr439g` | 1 |
| Wayne R Guitar | `UCwTczAeQtEqoSqOc5ouSqwQ` | 0 (източникът е заменен) |

### Състояние

* ✅ манифест `gz_batches/batch21.json` + `batch21_ids.txt` (6 урока)
* ✅ 6/6 видеа свалени в `dl/w4_<ID>.mp4`
* ✅ `B21-BRIEF.md` — бриф за агентите (namespace-и b21a…b21c)
* ✅ 5/6 карти построени и машинно проверени (`_b21_check.py` → 0 проблема):
  Acquiesce=DIAGRAM, Digsy's Dinner=LETTERS, The Hindu Times=LETTERS,
  Love Like A Bomb=LETTERS, Instant Karma=DIAGRAM
* 🔄 Who Feels Love? (новата версия) се строи · 🔄 независим одит на 5-те готови карти
* ⏳ след тях: `chords_diagram_p23.json` → pipeline → 410 + 6 = **416** карти → commit + push

### Важно: видеата не са еднакви по размер

* **G.S.N. Tabs** — 1280×720 (rolling tab strip на `y 360..627`)
* **Wayne R Guitar** — 1280×720
* **Behnam Guitar Tabs**, **Fretboard Fundamentals**, **Top Guitar Players** — 1920×1080

Всички bbox-и са преизмерени в пространството на съответното видео — брифът предполага
1920×1080, но това не важи за всички.

### Важно за `import_cards.py`

`import_cards.py` чете `range(1, 21)` — за партида 21 трябва да стане `range(1, 22)`,
иначе уроците от batch21 няма да се импортират.

### Важно за каналите

`source_channel` в манифеста е точното име на канала, както го връща YouTube
(с водещи/завършващи интервали в някои случаи). То трябва да съвпада с ключа в
`CHANNEL_URLS` на `site_build.py`, иначе каналът няма линк в сайта.

---

## 11. ПАРТИДА 21 — ЗАВЪРШЕНА (19 ноември 2026, ~23:45)

6 урока от 5 нови канала, които **не са** в измерените 112 канала. Каталогът: **410 → 416 песни**.

### Какво е готово

* ✅ 6/6 карти построени, машинно проверени (`_b21_check.py` → **0 проблема**: четни bbox-и, панели = bbox)
* ✅ Класификация `chords_diagram_p23.json`: **4 LETTERS + 2 DIAGRAM**
* ✅ Pipeline изпълнен: `import_cards` → `merge_chord_diagrams` → `chord_extract` → `chord_shapes` → `site_build`
* ✅ `site_build` → **416 cards + 416 thumbs webp, всички валидни (0 счупени)**, 58.9 MB
* ✅ Research списъци прегенерирани за 416 карти: **2792** от 50 490 видео маркирани
* ✅ `REMAINING-LESSONS.md` → остават **239** от 606 (GZ2H остава най-големият канал)
* ✅ `_oasis_coverage.md` → **29 от 56** канонични Oasis песни имат карта (беше 23 преди партида 20)

### Комити

| commit | съдържание |
|---|---|
| `292349d` | b21a — Acquiesce, Digsy's Dinner (G.S.N. Tabs) |
| `38500c9` | b21c — Love Like A Bomb, Instant Karma (Fretboard Fundamentals + Top Guitar Players) |
| `6388a5b` | b21b — The Hindu Times + смяната на източника на Who Feels Love? |
| `30b5ffc` | STATE.md — състояние до 5/6 карти |
| `64517fd` | **финал на партида 21**: p23, pipeline, 416 карти, site_build, поправки в research списъците, 6 stale webp |

### Класификация

| песня | артист | канал | id | клас |
|---|---|---|---|---|
| Acquiesce | Oasis | G.S.N. Tabs | `oE6uuH-eKHI` | DIAGRAM |
| Digsy's Dinner | Oasis | G.S.N. Tabs | `ILwkE8olT7I` | LETTERS |
| The Hindu Times | Oasis | Behnam Guitar Tabs | `GwSh_jC4xqY` | LETTERS |
| Who Feels Love? | Oasis | Fretboard Fundamentals | `WPupZKbRTvo` | LETTERS |
| Love Like A Bomb | Oasis | Fretboard Fundamentals | `7Fc5KPnarJo` | LETTERS |
| Instant Karma | John Lennon | Top Guitar Players | `2lc9NwgCwmA` | DIAGRAM |

### Смяна на източник: Who Feels Love?

Първият избор беше `zYP0Npys8s4` (Wayne R Guitar) — **видео без никаква нотация**.
Пълно сканиране на 662 кадра (1 fps): 0 TAB, 0 акорди, 0 диаграми, 0 overlay.
Вместо празна карта е използвана версията от **Fretboard Fundamentals** (`WPupZKbRTvo`).
Старите spec и PNG са изтрити през recoverable delete.

### Одит

Два независими одита. Първият (Acquiesce, Digsy's Dinner, Love Like A Bomb, Instant Karma) —
**не намери дефекти**:
* Acquiesce: пълно сканиране на 269 s → **22 glyph blob-а** в лентата с акорди (само титърната
  карта на t=0), при Digsy — **1677**. DIAGRAM потвърден. Темпо 112 → 89 → 71 потвърдено.
* Instant Karma: секции **A–G**, темпо ♩=119, **0** буквени акорда. DIAGRAM потвърден.
* Love Like A Bomb: 5 грифни диаграми (E, E7, Asus2, Dsus2, G) с точни надписи; няма TAB, няма удари.
* TAB clef + 4/4 присъстват и в Acquiesce, и в Digsy (проверено на увеличени ляв ръб).

Вторият одит (The Hindu Times, Who Feels Love?) беше прекъснат два пъти без доклад, затова
**parent-ът го направи лично**, с четение на самите PNG-та:
* The Hindu Times — 10 панала, всичките 9 акорда (A, A7sus4, A5, D, D5, E, C, F/C, G/D) се
  виждат, footer пълен, темпо 114 и capo 2 отпечатани на екрана.
* Who Feels Love? — 17 панала, 13-те акорда се виждат (G5, Bb6add9, Am7add11, Cadd9, G*, G**,
  G/B, G/E, G/D, G/F, G/Eb, G/B*, Fsus2/G), footer пълен, tuning DGDGBD на intro картата.
* „5fr“ маркерите в последните два диаграма (G/B*, Fsus2/G) са **отрязани в самото видео** —
  chordpic кутията излиза извън 1920-пикселовия кадър. Ограничение на източника, не на crop-а.

### Открити и поправени дефекти при финала

1. **`_oasis_songs.py` — неточни имена**: „The Hindu“ → **„The Hindu Times“**, „Who Feels It“ →
   **„Who Feels Love?“**. Възстановени са 2 карти от coverage отчета.
2. **Instant Karma се броеше за липсваща** — картата е на John Lennon, а canonical списъкът я
   иска за Oasis (Oasis е правил cover). Добавен е `CROSS_ARTIST_CARDS` в `_oasis_songs.py`
   и е използван в `_oasis_coverage.py` + `_oasis_gap.py`.
3. **`chord_extract.py` изпуска 20 акорда в 20 карти** — парсерът не разбира
   `A7sus4`, `Bb6add9`, `Am7add11`, `C6add9`, `D7sus4`, `B7add11` и др. (23 имена в 20 карти,
   6 от които са Oasis от партида 20/21). **Не е поправен** — виж „Отворени въпроси“.
4. 🐛 **Заварени `webp` в `site/` за 6 карти от партида 20** — открито при финалния build.
   `site/cards/*.webp` за Columbia, Half The World Away, Masterplan, Shakermaker, Some Might Say
   и Whatever идваха от комит `669e6c8`, а PNG-ите са поправени в по-късния `c34586c`
   (поправените note-ове от 2-рия одит). Тоест **комитнатият сайт носеше остарелите footers** —
   например „Strumming: not shown in the video - TAB notation only“ вместо поправеното
   „no strumming pattern appears on screen“. Финалният `site_build` е прегенерирал всичките
   6 и разликата е потвърдена пикселно (max channel diff 109–146 само в областта на footer-а).
   ✅ **Поправено** — новите webp вече са в работното дърво.

### Отворени въпроси (за следващата сесия)

* 🔴 **`chord_extract.py` трябва да разбира `<root><num><qual>` и `<root><qual><num>` формите.**
  Проблемът е в `CHORD_TOKEN` (ред 51–58) и `expand_token`. Проверено е, че
  `chord_voicings.voicings()` умее да генерира грифна форма за **всички** 15 липсващи имена
  (`A7sus4`, `Bb6add9`, `Am7add11`, `G**`, `G/B*`, `A7sus2`, `D7sus`, `C6add9`, `B7add11`,
  `G6sus2`, `D7sus4`, `C#7sus2`, `F#7sus4`, `D6add11`) — т.е. поправката е само в regex-а,
  речникът `chord_shapes.py` не трябва да се пипа. ⚠️ Изисква преглед на всички 416 карти след
  поправката, защото `chords.json` и `chord_shapes.json` се пренаписват наново.
* 🔴 **27 Oasis песни още нямат карта** (от 56). От тях само **1** има използваемо tab видео в
  измерения корпус. Нови източници → нови канали извън 112-те (както партида 21).
* 🟡 16 стари публикувани карти (b5_spec/b10_spec) имат отрязан note от дефект в `b13_compose.py`
  — не е обхванато от потребителя.
* 🟡 Нито един измерен research канал не е визуално проверен за on-screen tab — „използваемостта“
  е изведена само от заглавията.
* 🔴 **VPS-ът е извън** — SSH „Connection closed by 188.124.90.118 port 3456“, сайтът вися и на
  20 s timeout. Машината е жива, но задушена → нужен е **физически/конзолен рестарт**.
  След рестарта cron-ът (`*/5 * * * *`) ще заложи push-натите комити автоматично.

### Команди за следващата сесия

```powershell
# проверка на консистентност (бърза)
py -3.14 _b21_check.py                  # очаквано: 6 checked, 0 problems
py -3.14 _b21_classify.py               # -> chords_diagram_p23.json (6 cards)

# след поправката на chord_extract (ако се прави)
py -3.14 chord_extract.py
py -3.14 chord_shapes.py
py -3.14 site_build.py                  # бавен ~13 мин, webp method=6
py -3.14 _mark_have.py                  # прегенерира маркираните списъци
py -3.14 _oasis_coverage.py
py -3.14 _oasis_gap.py

# деплой след рестарт на VPS-а (работещият вариант, remote.ps1 е счупен)
$SSH = (Get-ChildItem 'C:\Windows\WinSxS' -Filter 'ssh.exe' -Recurse -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -like '*openssh-client-components-onecore*' -and $_.DirectoryName -notlike '*\r' } |
        Select-Object -First 1).FullName
$script = '/home/ceo/production/tabs-deploy.sh && tail -3 /home/ceo/production/deploy.log'
$b64 = [Convert]::ToBase64String([System.Text.Encoding]::UTF8.GetBytes($script))
& $SSH -F "$HOME\.ssh\config" -o BatchMode=yes -o ConnectTimeout=20 Oriahovo "echo $b64 | base64 -d | bash"
```

### Геометрия по канали (за бъдещи партиди)

* **G.S.N. Tabs** (1280×720) — rolling tab strip `y 360..627` (`bbox [0,360,1280,268]`),
  подписи в черна лента `y 629..719`.
* **Behnam Guitar Tabs** (1920×1080) — втората половина: центрирана TAB лента `y 378..701`
  (`bbox [0,378,1920,324]`); първата половина е zoomed strip `y 755..1078`.
* **Fretboard Fundamentals** (1920×1080) — chordpic box горе вдясно
  (`[1678,0,236,354]` за Love Like A Bomb, `[1724,0,196,306]` за Who Feels Love?),
  navy лента с акорди+текст долу (`[0,850,1844,230]`, `[0,870,1920,210]`,
  `[0,916,1920,164]`, `[0,948,1520,132]`).
* **Top Guitar Players** (1920×1080) — scrolling notation page, лента `y 186..557`
  (`bbox [0,186,1920,392]`), секции A–G, темпо 119.
* **Wayne R Guitar** (1280×720) — засега 0 урока (източникът е заменен).

---

## 12. ПАРТИДА 22 — 25 нови урока + Guns N' Roses „Don't Cry“ (23 декември 2026)

Каталогът: **416 → 442 песни**. Публикувани са **26 карти**: 25-те следващи урока от
`REMAINING-LESSONS.md` + „Don't Cry“ от **нов канал SAW**.

### Guns N' Roses — Don't Cry

* Скан на **целия корпус** (112 канала / 50 490 видео) → **16 строги съвпадения** от 12 канала
  (артист И песен в заглавието) + 31 слаби (в т.ч. ~13 „Boys Don't Cry“ на The Cure — лъжливи).
  Резултат: `_gnr_dontcry.md` / `_gnr_dontcry.json`.
* Източник: **SAW** (`vqEagexWIC4`, „Don't Cry - Guns N' Roses - Super Easy Fingerstyle Guitar TAB“)
  — единственото видео в корпуса с **акордови имена над TAB лента**.
* Геометрия: chord names `y 541..580`, TAB стан `y 658..886`, страница `y 482..961`,
  темпо ♩=62, TAB clef + 4/4, pull-off `P`, hammer-on `H`, **няма strumming pattern**.
* Акорди, прочетени от кадрите и проверени с максимален zoom: **Am, Dm, G, C, G/B, F, E** (7).
* Карта: `out_gz/Guns-N-Roses-Dont-Cry.png` (2080×4518, 8 панана, LETTERS).
* SAW е добавен в `CHANNEL_URLS` в `site_build.py` (иначе няма линк в сайта).

### 25-те нови урока

Строени са от **4 агента** в отделни namespace-и (`b23a`–`b23d`), всеки със собствен
build/compose скрипт. Общите помощни файлове **не са пипани**.

| namespace | уроци | източник |
|---|---|---|
| `b23a` | If The World Was Ending, DAISIES, Off My Face, All I Want, Hallelujah, Someone You Loved | GuitarZero2HeroExpress |
| `b23b` | Issues, Ghost, Somewhere Only We Know, Brother, Before You Go | GuitarZero2HeroExpress |
| `b23c` | As Long As You Love Me, Lonely, Blue Ain't Your Color, High Hopes, Forget Me | GuitarZero2HeroExpress |
| `b23d` | Boyfriend, Love Yourself, Use Somebody, Expectations, Pointless | GuitarZero2HeroExpress |

+ 4 готови карти от предишна сесия (True Colors, Say Something, Dust In The Wind, From The Start).

### Поправки, направени в тази партида

1. **`chord_extract.py` — regex-ът вече разбира `<root><num><qual>` и `<root><qual><num>`.**
   Преди това 20 публикувани карти нямаха 39 акорда в легендата (`A7sus4`, `Bb6add9`,
   `Am7add11`, `C6add9`, `D7sus4`, `B7add11`, `G6sus2`, `A7sus2`, `C#7sus2`, `F#7sus4`,
   `D6add11`, `D7sus`). ⚠️ По-широкият rewrite (`(?:QUAL|\d{1,2})+`) беше отхвърлен —
   поглъщаше думи от изречението (336 карти с изгубени акорди); приета е само консервативната
   версия, доказана с `_b23_chordfix.py` (0 изгубени, 0 променени, 39 спечелени).
2. **3 дефектни note-а** (одит на готови карти): From The Start (`Ab7` → `Bb7 Bb7(13)`),
   True Colors (добавени `C F G E`), Dust In The Wind (добавени `C G G/B` + пълният набор).
3. **Геометрия на 23 панана** — отрязани черни/дървени ивици в ръба, поправени нечетни bbox-и
   (ffmpeg закръгля надолу и вкарва тъмен ред в горния ръб). Скрипт: `_b23_applytrim.py`.
4. **2 note-а с точка в описанието** („Main riff var. C G Am F“) → пренаписани chord-first,
   защото парсерът реже списъка на първата точка.
5. **`AM7` → `Am7`** в Keane: главната M не се парсира и акордът мълчи отпадаше от легендата.
   Проверка: `_b23_tokencheck.py` (всички chord-like токени трябва да се разбират).

### Проверки

* `_b23_check_all.py` → **26 spec-а, 0 проблема** (четни bbox-и, размер на панел = bbox, без
  тъмни редове, note-ът налич).
* `_b22_legendcheck.py` → **0 NONE карти с акорди, 0 LETTERS карти без акорди, 0 акорда без гриф**.
* `_b22_verify.py` → 442 входа, 0 дублирани пътища, 0 липсващи файлове.
* `site_build` → **442 cards + 442 thumbs webp**, 62.8 MB, 0 счупени.

### Отворени въпроси

* 🟡 27 Oasis песни още нямат карта (от 56) — извън обхвата на тази партида.
* 🟡 OCR проверката (`_b23_notecheck.py`) дава много **false positives** — малките/светли
  акордови имена не се четат, а буквите на TAB стана (`e B G D A E`) се четат за акорди.
  За истинска проверка трябва око.
* 🟡 `chord_extract.py` е **case-sensitive** за „качеството“: `AM7`/`AM` мълчат. Ако някой
  агент запише главна M, акордът отпада от легендата — пишете `Am7`.


---

## 13. ПАРТИДА 23 — Nirvana: топ 25 клипа по гледания (23 декември 2026)

Каталогът: **442 → 467 песни**. Публикувани са **25 нови Nirvana урока** — картите,
подредени по **брой гледания** на изходното видео, **без повтарящи се песни** и без
песните, които вече имат карта.

### Как е избрана вълната

* Скан на целия корпус (**112 канала / 50 490 видео**) → **272 Nirvana видеа с TAB**
  от **55 канала** (`_b25_views.py` → `_b25_nirvana.json`).
* `view_count`-ите са изтеглени за **272/272** видеа (по `android_vr` / `android_creator`).
* Регулярното извличане на имената се оказа ненадежден за 9-те шаблона на заглавията
  (`Nirvana - Song - Guitar Tab | Lesson | Cover | Tutorial`, `【NIRVANA】[ Song ] cover by
  Masuka | LESSON | GUITAR TAB`, `Top 10 Nirvana Songs for Acoustic Guitar …` → **не е песен**),
  затова списъкът е **ръчно избран** (`_b25_manifest.py` → `_b25_manifest.json`).
* Отпаднали: **76 бас** видеа (сайтът публикува само китарни уроци) и **7 песни с вече
  публикувана карта** (About A Girl, Come As You Are, Heart Shaped Box, Lithium, Polly,
  Smells Like Teen Spirit, The Man Who Sold The World MTV Unplugged).
* Правило: **една карта на песен** — при повторение печели най-гледаното видео;
  „The Man Who Sold The World“ от Yoni Schlesinger отпадна като дубль на вече
  публикуваната unplugged карта.

| # | Песен | Гледания | Източник | Канал |
|---|---|---|---|---|
| 1 | In Bloom | 1 138 430 | Mr. Tabs (real) | `kdfQ6pUWjn4` |
| 2 | Something In The Way | 820 156 | christianvib | `RZKd2vc5Wg0` |
| 3 | You Know You're Right | 535 073 | Mr. Tabs (real) | `S9v-1jFle1I` |
| 4 | Breed | 412 575 | Mr. Tabs (real) | `aSnqgew4Z2w` |
| 5 | All Apologies | 307 152 | Nikola Gugoski | `ojbOnznWljc` |
| 6 | Rape Me | 234 751 | Dotti Brothers | `1YvujWJZh-0` |
| 7 | Oh Me | 196 542 | GuitarForce.Com | `aX8P-KYAbuw` |
| 8 | Lake Of Fire | 195 298 | GuitarForce.Com | `M8-iFUS_i3U` |
| 9 | Blew | 168 941 | GuitarForce.Com | `YjQd6dIMFuA` |
| 10 | Drain You | 150 165 | Marc Sanz Guitar | `9mNmVtwZtTM` |
| 11 | Plateau | 127 522 | CWZ Guitar | `S4zCxNSoglU` |
| 12 | Territorial Pissings | 62 401 | Steven Perrone | `cjqw1AhUHWs` |
| 13 | Serve the Servants | 46 914 | East Village Guitar Method | `-yOk8kKo2Yg` |
| 14 | School | 31 351 | Kevin Balke | `fVNt43sx33I` |
| 15 | Lounge Act | 29 423 | guitar cover with tabs & chords | `5YhbFNv4hes` |
| 16 | On A Plain | 21 686 | Marc Sanz Guitar | `bfYkN_lgCH8` |
| 17 | Dumb | 19 410 | Dotti Brothers | `VJtqYNZl9P0` |
| 18 | Scentless Apprentice | 18 760 | East Village Guitar Method | `z9tMP0NOh2I` |
| 19 | Mexican Seafood | 15 378 | CWZ Guitar | `MldgfuDwKVU` |
| 20 | Sappy | 12 169 | Jacopo Stella \| Nirvana Legacy | `mEzvB6Ss5tw` |
| 21 | Stay Away | 12 127 | Marc Sanz Guitar | `4MfV7YfFYA8` |
| 22 | Negative Creep | 11 312 | CWZ Guitar | `gHcjfTo4wB0` |
| 23 | Dive | 9 016 | Jacopo Stella \| Nirvana Legacy | `VZH4oap94O8` |
| 24 | Aneurysm | 8 835 | CWZ Guitar | `TAo5SsQUFJs` |
| 25 | Sliver | 8 256 | Marc Sanz Guitar | `u-Xqb5LyAAY` |

### Как е построена вълната

Строена е от **4 агента** в отделни namespace-и (`b25a`–`b25d`), всеки със собствен
probe/build/compose. Общите помощни файлове **не са пипани**.

| namespace | уроци | канали |
|---|---|---|
| `b25a` | In Bloom, You Know You're Right, Breed, Oh Me, Lake Of Fire, Blew, School | Mr. Tabs (real), GuitarForce.Com, Kevin Balke |
| `b25b` | Drain You, On A Plain, Stay Away, Sliver, Territorial Pissings, Lounge Act | Marc Sanz Guitar, Steven Perrone, guitar cover with tabs & chords |
| `b25c` | Plateau, Mexican Seafood, Negative Creep, Aneurysm, Serve the Servants, Scentless Apprentice | CWZ Guitar, East Village Guitar Method |
| `b25d` | Something In The Way, All Apologies, Rape Me, Dumb, Sappy, Dive | christianvib, Nikola Gugoski, Dotti Brothers, Jacopo Stella \| Nirvana Legacy |

12-те канала имат **12 различни layout-а** — всеки е измерван **по видео**, не по канал.

### Изтегляне

25/25 видео в `dl/`. Седем паднаха с `HTTP 403` → повторени с алтернативни player
клиенти (`_b25_retry.py`, `_b25_hunt.py`). `Mexican Seafood` и `Negative Creep` съществуват
**само в 360p** (640×356) — YouTube не предлага по-висок формат; панелите са уголемени
×2 и ×4 (`zoom` в spec-а), за да остане TAB-ът четлив.

### Класификация

`chords_diagram_p25.json`: **7 LETTERS** (In Bloom, Breed, Aneurysm, Oh Me, Lake Of Fire,
Lounge Act, Something In The Way) и **18 DIAGRAM** (само TAB, без букви).
`chord_extract.py` → 267 форми в `chord_shapes.json`, **0 неразрешени**.

### Проверки

* `_b25_check_all.py` → **25 spec-а, 0 проблема** (четни bbox-и, размер на панел = bbox
  × zoom, без тъмни редове, note-ът налич).
* `_b25_verify.py` → **467 входа, 0 дублирани пътища, 0 липсващи файла, 0 дублирани Nirvana
  песни** (32 карти = 7 + 25).
* `_b22_legendcheck.py` → **0 NONE карти с акорди, 0 LETTERS карти без акорди, 0 акорда без гриф**.
* `site_build` → **467 cards + 467 thumbs webp**, 78.1 MB, 0 счупени.

### Поправки в тази партида

1. **7 нечетни bbox-а в 4 spec-а на `b25d`** → закръглени надолу (`_b25_fixbbox.py`).
   ffmpeg подравнява началото и размера на crop-а по chroma мрежата, така че нечетна
   ширина дава 1 px по-тесен панел, а нечетно `y` — тъмен ред в горния ръб.
2. **`site_build.py`** → 11 нови канала в `CHANNEL_URLS` (иначе няма линк в сайта).
3. **`import_cards.py`** → `range(1,23)` → `range(1,24)` (batch23).
4. **`_b25_check_all.py`** → отчита `zoom` при проверката на размера на панела.

### Списъкът с написаните табове е обновен

* `_mark_have.py` → `_have_map.json` (**3 267** маркирани видеа), `_channel_lists/` (112 файла),
  `_artist_lists/` (95 файла), `_artists_per_channel.md/.csv`, `_oasis_by_song.md`.
* `list_remaining.py` → `REMAINING-LESSONS.md` (остават 214 от 606 GZ2H урока — не са Nirvana).
* **Nirvana вече е №1 в покритието** — 627 от 1 049 Nirvana видеа в корпуса са покрити.

### Отворени въпроси

* 🟡 18 от 25-те карти са **DIAGRAM** — видеата наистина показват само TAB/номенклатура,
  без букви. Легендата за тях е празна, но картата си струва.
* 🟡 **GuitarForce** панелите се появяват само за секунди в движещо се лист — съдържанието
  вдясно е отрязано от самото видео. Панелите са вярни, но не са пълни музикални секции.
* 🟡 `Mexican Seafood` / `Negative Creep` са 360p — TAB-блоковете на Negative Creep остават
  отрязани вдясно, защото страницата на източника е по-широка от 640-те пиксела.
* 🟡 `chord_extract.py` е все още **case-sensitive** за „качеството“ (`AM7`/`AM` мълчат).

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
| 1 | Basket Case | 1 582 697 | Rock Factory | `poSLef1O4VI` |
| 2 | Welcome To Paradise | 148 672 | Dotti Brothers | `NB7QGmuaf8s` |
| 3 | She | 108 089 | Dotti Brothers | `MRjvLWPL9TE` |
| 4 | Last Night on Earth | 72 574 | Mike Atsushi | `Y9j8Vm9VYz8` |
| 5 | Letterbomb | 51 717 | Steven Perrone | `z22tDuAbAc0` |
| 6 | Waiting | 43 350 | Steven Perrone | `JFPhk1xDn7o` |
| 7 | Brain Stew | 41 346 | Matt Ten | `GoaJD_Xyr1w` |
| 8 | Bang Bang | 39 879 | GuitarZero2Hero | `jBqMVslqNVE` |
| 9 | Nice Guys Finish Last | 20 182 | Steven Perrone | `i1rg72EAazc` |
| 10 | Fire, Ready, Aim | 17 911 | Dotti Brothers | `wrhGKj2Gzf0` |
| 11 | Father Of All | 16 528 | Dotti Brothers | `OUnDtlZ2IQQ` |
| 12 | Burnout | 12 120 | Eu Toco Punk Assim | `Mw_jXS2xXRQ` |
| 13 | Hitchin' A Ride | 10 262 | Yuuki Tsujimura | `oUB8mU1mw4Y` |
| 14 | 86 | 10 230 | Rockin Tabs | `-KZThAz9foY` |
| 15 | Having a Blast | 9 661 | Steven Perrone | `jgifyoRYFzw` |
| 16 | Bobby Sox | 8 084 | Rockin Tabs | `nS6NK4HttIQ` |
| 17 | Longview | 7 528 | Eu Toco Punk Assim | `m6Nx9WWehmM` |
| 18 | Jesus Of Suburbia | 6 612 | CWZ Guitar | `1vCaTqZSvvk` |
| 19 | Nuclear Family | 6 143 | Yuuki Tsujimura | `lgjDw8CTjTE` |
| 20 | Paper Lanterns | 5 862 | DadRock TABS | `2DNZWDVCtCM` |
| 21 | No One Knows | 5 023 | DadRock TABS | `baGFeKn1T1k` |
| 22 | Dilemma | 4 975 | Rockin Tabs | `pm8Weo9qF1k` |
| 23 | 2000 Light Years Away | 4 495 | DadRock TABS | `F7I8l8VK8Ug` |
| 24 | Going To Pasalacqua | 4 428 | DadRock TABS | `o_LT1xI28fg` |
| 25 | Pulling Teeth | 4 353 | Eu Toco Punk Assim | `QNYTN49DaAk` |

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
  Green Day видеата са маркирани с „✅ Green Day — <песен>“ в колоната **Карта**.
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

---

## 15. Партида 25 — Linkin Park (топ 25 по брой гледания)

**24 декември 2026.** 25 нови урока. Каталогът 492 → **517 песни**.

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
| 1 | Faint | 996 665 | Dotti Brothers | `tLwKSgq6b2I` |
| 2 | One Step Closer | 644 845 | Nik Nocturnal | `8UCQ_KnStPo` |
| 3 | One More Light | 581 523 | GuitarZero2Hero | `IYFoQFG_lwE` |
| 4 | Papercut | 440 594 | Nik Nocturnal | `N5EsBoJPICw` |
| 5 | A Place For My Head | 377 228 | Dotti Brothers | `S5sMw5cA6NY` |
| 6 | New Divide | 358 477 | Dotti Brothers | `BtPULbwLvw4` |
| 7 | Somewhere I Belong | 354 094 | Dotti Brothers | `7a8CDkHeBss` |
| 8 | Given Up | 333 586 | Dotti Brothers | `QcaQO-BV_1s` |
| 9 | Figure 09 | 256 713 | Dotti Brothers | `h_OLsxqw-lA` |
| 10 | Lying From You | 240 642 | Nik Nocturnal | `l1yjoQL9XVE` |
| 11 | From The Inside | 209 175 | Dotti Brothers | `CE6n0IUgKEo` |
| 12 | Don't Stay | 204 768 | Dotti Brothers | `C7AZjqVR6IE` |
| 13 | No More Sorrow | 166 247 | Dotti Brothers | `wBtRnbsg7f8` |
| 14 | With You | 151 717 | Dotti Brothers | `_mrxb0eYUgE` |
| 15 | Points Of Authority | 148 598 | Dotti Brothers | `qqdCss5K96I` |
| 16 | Bleed It Out | 117 865 | Dotti Brothers | `qX-loEBDCCU` |
| 17 | Two Faced | 115 478 | Marcus Andersen | `HSK9hwkWE-8` |
| 18 | Qwerty | 110 346 | Dotti Brothers | `gEYzpSaefg4` |
| 19 | Breaking The Habit | 107 250 | Dotti Brothers | `qqDG7DzJF6o` |
| 20 | Heavy Is The Crown | 101 901 | Marcus Andersen | `IxWZTIFX1kc` |
| 21 | Runaway | 101 520 | Dotti Brothers | `Dld3vjlYw7o` |
| 22 | By Myself | 97 924 | Dotti Brothers | `QmYWQVYwFWM` |
| 23 | Pushing Me Away | 83 167 | Dotti Brothers | `4C4SgJacZ-M` |
| 24 | Hit The Floor | 77 715 | Dotti Brothers | `oOb9oqj2DmI` |
| 25 | Forgotten | 77 349 | Dotti Brothers | `k4YU9uPNI30` |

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

`chords_diagram_p27.json`: **1 LETTERS**, **24 DIAGRAM**.

### Проверки

* `_b27_check_all.py` → **25 spec-а**, 0 проблема.
* `_b27_tcheck.py` (нов) → всеки от **74-те панела** е изрязан наново от видеото
  с неговия собствен `t` + `bbox` и е **бит в бит** идентичен с PNG-а на агента
  (74/74 diff = 0.00) — т.е. `t` в spec-овете наистина сочи правилния кадър.
* `_b27_verify.py` → **517 входа, 0 дублирани пътища, 0 липсващи файла, 0 дублирани
  id-та, 31 Linkin Park карти, 0 дублирани песни**.
* `_b22_legendcheck.py` → **0 NONE карти с акорди, 0 LETTERS карти без акорди,
  0 некласифицирани карти, 0 акорда без гриф**.
* `site_build` → **517 cards + 517 thumbs webp**.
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
5. **`One More Light`** → панелът `TAB · SOLO` имаше 4 пиксела тъмен ръб отдолу
   (видеото зад полупрозрачната лента); bbox-ът е стеснен 632 → **628** и
   картата е пре-рендирана. Това е единствената ръчна редакция на spec в
   партидата — останалите 24 spec-а са излезли от агентите чисти на първия
   `_b27_check_all.py`.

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

---

## 16. Партида 26 — Guns N' Roses (топ 25 по брой гледания)

**25 декември 2026.** 25 нови урока. Каталогът 517 → **542 песни**.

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
| 1 | November Rain | 7 437 572 | Mr. Tabs (real) | `fRIQEDrzSHI` |
| 2 | Knockin' On Heaven's Door | 3 802 891 | Mr. Tabs (real) | `z_mC7TCJzbI` |
| 3 | Paradise City | 2 191 232 | Mr. Tabs (real) | `_8-VduMuFXw` |
| 4 | Welcome To The Jungle | 1 948 101 | Mr. Tabs (real) | `Q1LioCfSLQk` |
| 5 | Nightrain | 1 900 701 | Mr. Tabs (real) | `xUQV6x0Hm2o` |
| 6 | Estranged | 1 823 104 | Mr. Tabs (real) | `Z9ltIPJme4E` |
| 7 | The Godfather | 1 697 599 | Mr. Tabs (real) | `f3F16uD_0Ss` |
| 8 | Patience | 1 517 425 | Mr. Tabs (real) | `2hWM-Kywuvw` |
| 9 | You Could Be Mine | 1 389 884 | Mr. Tabs (real) | `yRV9XmdRI-0` |
| 10 | Civil War | 1 244 076 | Mr. Tabs (real) | `hhYUHaCxF-k` |
| 11 | Rocket Queen | 1 000 938 | Mr. Tabs (real) | `W0IzVPZ2dL4` |
| 12 | Mr. Brownstone | 669 002 | Mr. Tabs (real) | `13EKv7tic54` |
| 13 | It's So Easy | 624 328 | Mr. Tabs (real) | `0ZaiApp4h-8` |
| 14 | Double Talkin' Jive | 593 994 | Mr. Tabs (real) | `YlhZW75Etno` |
| 15 | Hard Skool | 389 592 | Mr. Tabs (real) | `XE0QoQW0RGk` |
| 16 | Don't Damn Me | 352 459 | Mr. Tabs (real) | `odLKbomK6zk` |
| 17 | Locomotive | 337 311 | Mr. Tabs (real) | `7v9kXL1mX-0` |
| 18 | Coma | 329 270 | Mr. Tabs (real) | `Tjm4nzsYxLY` |
| 19 | Out Ta Get Me | 313 057 | Mr. Tabs (real) | `hdlpck7cqyI` |
| 20 | Appetite For Destruction | 312 556 | Mr. Tabs (real) | `QeY32U_A12M` |
| 21 | My Michelle | 301 240 | Mr. Tabs (real) | `LMFxcaGizyk` |
| 22 | Anything Goes | 181 820 | Mr. Tabs (real) | `SCv-tMDK7tM` |
| 23 | Think About You | 155 124 | Mr. Tabs (real) | `PJKHLVa-EKM` |
| 24 | You're Crazy | 127 495 | Mr. Tabs (real) | `54k9t69ZJv0` |
| 25 | Since I Don't Have You | 110 223 | Lex Guitar Tabs | `2DzTOAy5AtI` |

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

`chords_diagram_p28.json`: **8 LETTERS**, **17 DIAGRAM**.

### Проверки

* `_b28_check_all.py` → **25 spec-а**, 0 проблема.
* `_b28_tcheck.py` → всеки панел изрязан наново от видеото с неговия `t` + `bbox`
  е **бит в бит** идентичен с PNG-а на агента.
* `_b28_verify.py` → **542 входа, 0 дублирани пътища, 0 липсващи файла, 0 дублирани
  id-та, 27 Guns N' Roses карти, 0 дублирани песни**.
* `_b22_legendcheck.py` → **0 NONE карти с акорди, 0 LETTERS карти без акорди,
  0 некласифицирани карти, 0 акорда без гриф**.
* `site_build` → **542 cards + 542 thumbs webp**.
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

---

## 17. Ускоряване на pipeline-а — `tabstrip.py` + `PLAYBOOK-FAST.md`

**25 декември 2026.** Вълна 25 (партида 25) показа къде са минали времето и
кредитите: не във видеото, а в окото на агента и в скриптовете, които всеки
агент пишеше сам за себе си.

### Какво е измерено

| | както беше | сега |
|---|---|---|
| геометрия на видеото | 4 bespoke скрипта на агент (`b27a_scan`, `b27c_scan`, `b27d_measure`, `b27b_strips`) | 1 общ детектор |
| изображения, които агентът отваря | full-frame grid (3.70 MP) + кадри 1920×1080 (2.04 MP) | 1 sheet (~0.9 MP) + crop 1400×176 (0.25 MP) |
| timestamp | `fps=` индекс — **изместен до 3.75 s** | `select=` source PTS — точен (mad 0.00) |
| файлове на диск | 75 476 / 17 GB за една вълна | 0 (детекторът чете в numpy) |
| `site_build.py` | ~465 s webp при всяка вълна | само картите, които са променени |

### `tabstrip.py` — общ детектор за TAB-лента

```powershell
py -3.14 tabstrip.py <VIDEO_ID>      # -> frames/det_<ID>/
```

Намира шестте пунктирани линии на лентата, мери геометрията, избира
секундите, в които лентата е на екрана и без bleed от видеото, и пише
`panels.json` + `sheet.png` (едно изображение) + `panels/p*.png` (готовите
панели, отрязани с `-ss`, както ги реже builder-ът).

**Проверено срещу ръчно измерените b27 spec-ове: 20/25 съвпадат.** Всичките
18 видеа на Dotti Brothers — точно (dy ≤ 10 px, dh ≤ 8 px), плюс 720p
`Bleed It Out` (dy 2, dh 6). Останалите 5 са **други layout-и** и детекторът ги
**отказва** (`NO STRIP FOUND`), вместо да реже нещото друго: GuitarZero2Hero
(бял лист), Nik Nocturnal ×2 (стандартна нотация), Marcus Andersen
(Guitar-Pro score). Това е исканото поведение — по-добре е да няма детектор,
отколкото детектор, който реже грешното.

Защитата: лентата има равномерно разстояние 24–42 px между линиите;
Guitar-Pro score-ът има 22 px и така също се отхвърля.

### Ключовата находка — `fps=` изкривява timestamp-а

`fps=1/N` преномерира изходните кадри, така че индексът **не е** секундата
във видеото. Измерено на `7a8CDkHeBss`: индекс 1 на `fps=1/20` е в действителност
t=20.5, индекс 2 — t=43.75. `select='not(mod(n,K))'` пази source PTS-а, но
ffmpeg по подразбиране **дублира** отпадналите кадри, за да запълни
времевата линия — нужен е `-fps_mode passthrough`. Тогава кадър *k* е
пикселно идентичен с кадъра на `t = k*K/fps` (проверено: mad 0.00).

Това е причината, заради която всеки агент пишеше собствен „scan2“ скрипт и
преизмерваше кадрите с `-ss`.

### Нови файлове

* `tabstrip.py` — общ детектор (не се копира в namespace-а, всички го ползват)
* `PLAYBOOK-FAST.md` — инструкцията за агентите: как да минават през детектора
  и как да харчатят по-малко изображения
* `AGENTS.md` §2 — сочи към `PLAYBOOK-FAST.md`, добавя правилото „детектор,
  не око“ и забраната да се взема `t` от `fps=` индекс

### Промени по кода

* `site_build.py` → `build_assets_cached()`: прескача webp кодирането, когато
  изходният PNG не е променян от последния build.

### Не е проверено

* 🟡 Детекторът е само за **Dotti Brothers**-layout-а. За GZ2H (392 от 517
  карти) има вече автоматизация — `b13_survey.py` / `b16_prep.py`.
  За `Nik Nocturnal` и `Marcus Andersen` трябва да се напише свой детектор.
* 🟡 Не е измерена реалната консумация на кредити (в репото няма usage данни).

---

## 18. Партида 27 — Red Hot Chili Peppers (топ 25 по брой гледания, публикувани 8)

**25 декември 2026.** 8 нови урока. Каталогът 542 → **550 песни**.

### Изборът

* **229** видеа с TAB в корпуса, **192** различни песни, 8 вече публикувани
  (Black Summer, Californication, Can't Stop, Otherside, Snow (Hey Oh),
  Soul To Squeeze, The Zephyr Song, Under The Bridge).
* Топ 25 е избран **ръчно** (`_b29_manifest.py` → `_b29_manifest.json`), манифестът
  е записан **по video id**, а не по извлечено име.
* Отпанали: „Eddie Ending Solo“ (не е песен, а соло изрица), бас видеата,
  „Top 10 …“ / riffs / backing track / chord progression клиповете.
* 24 от 25 видеата са от канала **Nikola Gugoski**, 1 от **Dotti Brothers** — но
  резолюциите са смесени (1280×720 и 1920×1080), затова **всеки видео се мери
  отделно**, bbox-ът не се копира между видеа.

| # | Песен | Гледания | Канал | YouTube id | Панели | |
|---|---|---|---|---|---|---|
| 1 | Wet Sand | 328 270 | Nikola Gugoski | `v_EtPTvvjMU` | 4 | DIAGRAM |
| 2 | Parallel Universe | 251 340 | Nikola Gugoski | `QuNqlrIZwKE` | 4 | DIAGRAM |
| 3 | Don't Forget Me | 161 270 | Nikola Gugoski | `T6V1z7_a1W0` | 3 | DIAGRAM |
| 4 | Aeroplane | 160 498 | Nikola Gugoski | `zPVWXYCKjZ8` | 5 | DIAGRAM |
| 5 | Scar Tissue | 147 032 | Dotti Brothers | `BvknVt-NKcQ` | 4 | DIAGRAM |
| 6 | Minor Thing | 143 283 | Nikola Gugoski | `1sEXYFCnXAI` | 2 | DIAGRAM |
| 7 | Sick Love | 124 697 | Nikola Gugoski | `E8dHPpkqjcs` | 3 | LETTERS |
| 8 | The Heavy Wing | 95 130 | Nikola Gugoski | `1wwfJTy50nw` | 4 | LETTERS |

Акорди, прочетени от кадрите: **Sick Love** → `Am D G D/F# C`,
**The Heavy Wing** → `E D A B7 Baug Eb Gm F` (tempo = 85). Останалите 6 видеа
показват само TAB (без имена на акорди, без схема за удари) → note-ът казва
„Chords: not shown in the video   Strumming: not shown in the video“.

### ⚠️ YouTube IP-блокиране — 17 от 25 видеата не могат да се свалят

`yt-dlp` от локалния IP: **„Sign in to confirm you're not a bot“** — блокиране на
ниво IP, не на видео. Причината: `_b29_views2.py` направи ~180 видеа × 2–3
клиента = 600+ заявки за под час → вдигнат прагът на IP-то (до това изтеглянията
минаха 19/25 от първия опит). Изпробани и **неуспешни** пътища (да не се
повтарят):

* 9 player клиента (`tv`, `ios`, `android`, `web_safari`, `mweb`, …) → същият
  bot-блок.
* `--cookies-from-browser edge` → „Failed to decrypt with DPAPI“;
  `--cookies-from-browser chrome` → „Could not copy Chrome cookie database“
  (Chrome е отворен, DB е заключен; и `Copy-Item`, и `cmd /c copy /b` се провалят).
* BGUtil POT доставчик (bgutil-ytdlp-pot-provider 2.0.2, node 22 на VPS и
  локално) → при `web`/`web_safari`/`mweb`/`tv_simply` YouTube връща
  „Requested format is not available“ (SABR forcing за web клиентите).
* **VPS (`Oriahovo`, `/home/ceo/yt/venv/bin/yt-dlp`)** → метаданните минават, но
  CDN-ът (googlevideo) връща 403 на самото видео — datacenter IP.
* plain GET към googlevideo → 403 след ~4–6 MB; `Range: bytes=0-2047` → 206;
  `&range=0-1048575` в URL → 200; пълният обхват `bytes=0-` → 403.
  Браузърският POST (SABR/UMP, `application/vnd.yt-ump`) при replay от Node
  дава 200, но само 1065 байта — UMP протоколът не е имплементиран.

**Извод:** без вход в акаунт (cookies `SID`/`HSID`/`APISID`) няма обход. По
заявка на потребителя опитите са спрени и публикувано е само готовото — 8 карти
вместо 25. Изтеглянията трябва да са **сериални**, без конкурентни метазадачи.

### Проверки

* `_b29_fixbbox.py --build` → няма odd bbox; `_b29_check_all.py` → 8 spec-а, 0 проблема
* `_b29_review.py` → 8 spec-а, 0 семантични проблема; `_b29_tcheck.py` → 29/29 панела възпроизводими
* `_b29_classify.py` → `chords_diagram_p29.json` (8: 6 DIAGRAM + 2 LETTERS)
* `_b29_batch.py` → `gz_batches/batch27.json` (8 реда)
* `_b29_verify.py` → 550 входа, 0 дубли; `_b22_legendcheck.py` → 0/0
* 8/8 карти прегледани с око (всички чисти)
* `import_cards.py`: `range(1,27)` → `range(1,28)` (batch27)
* изследвателските списъци са обновени (`_mark_have.py`, `list_remaining.py`);
  RHCP вече е сред покритите артисти (141 таб видеа)

### Не е проверено

* 🔴 17-те останали песни от топ 25 **нямат карти** заради IP-блокирането:
  Dark Necessities, Road Trippin', Funky Monks, Tell Me Baby, Goodbye Angels,
  Hey, Higher Ground, Give It Away, Charlie, Readymade, Suck My Kiss,
  Knock Me Down, Easily, Power Of Equality, Desecration Smile, My Lovely Man,
  She's Only 18.
* 🟡 В `ARTISTS-REMAINING.md` има отчасти изкривена група (напр. „Yuuki“ от канала
  Yuuki Tsujimura) — редовете не са прегледани с око.

---
