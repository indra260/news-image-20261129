# News Image — 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/indra260/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/indra260/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-day newspaper front page that sums up the world's news of
**Sunday 29 November 2026** in a single 1024×1024 image — built for the
[make.fun](https://make.fun) competition
[news-image-20261129](https://make.fun/bounty/news-image-20261129)
($100 pool, 50 paid places).

## The day in the image

- **Lead — Spain:** 38.6 million Spaniards vote in a snap general election
  for all 350 Congress seats. Final polls put the conservative People's
  Party on about 31.5%, ahead of PM Pedro Sanchez's Socialists on 29%,
  with far-right Vox near 18% — enough, the polls say, for a PP–Vox
  majority.
- **Myanmar:** junta airstrikes kill about 60 people in three days — a
  wedding venue in Moe Bye (21 dead, five of them children) and a school
  in Magway (29 dead).
- **Earthquakes:** a magnitude 5.0 quake off Manhattan Beach rattles Los
  Angeles, its biggest since 2014; a 6.7 strikes deep under Kamchatka,
  Russia. No major damage from either.
- **Ukraine:** Zelensky confirms the sea-drone strike that sank a Russian
  corvette off Libya was carried out without EU coordination.
- **Israel:** Netanyahu is reported ready, in unity-government talks, to
  let ex-army chief Gadi Eisenkot serve first as premier in a rotation
  deal.
- **Britain:** the Department for Work and Pensions confirms a deliberate
  cyberattack caused an outage; payments continued.
- **World in brief:** Costa Rica holds UN rapporteur Francesca Albanese
  two nights at the airport; Argentina loses its bid to halt Falklands oil.
- **Also today:** Davis Cup final — Italy v Spain in Bologna; Gukesh and
  Sindarov draw Game 4 of the world chess title match, 2–2; Macy's 100th
  parade steps off a day late after the Thanksgiving storm.

Facts were checked against AP, Reuters, BBC, NYT and USGS reporting of
29 November 2026.

## How it works

`main.py` (Python 3, standard library only) draws the front page —
masthead, lead story with a poll bar chart, six story cards and an
also-today strip — and writes it to `/output/entry.png`. Text is rendered
from `fontdata.bin`, a bitmap font generated at build time from the system
DejaVu fonts and shipped as a binary asset, so the program needs no network
and no installed packages. The output is deterministic: repeated runs
produce byte-identical PNGs — verified with four runs (two plain, two under
`python3 -P -s`, the grader's flags), all sharing one sha256.

## Run it

```sh
python3 main.py          # writes /output/entry.png
```

## Verification

- Output: 1024×1024 PNG, 34,629 bytes (limit 1 MiB).
- Determinism: four runs — two plain, two under `python3 -P -s` — all
  produced sha256
  `689a237adf4658bbdec1fd745ab69ebabb315596deb199f1daf90813a843d84d`.
- QA: the rendered page was inspected visually; no text overflow, clipping
  or overlap remains.

## Files

- `main.py` — the program (stdlib only, deterministic)
- `fontdata.bin` — bitmap font asset (DejaVu-derived, binary)
- `README.md` — this file
