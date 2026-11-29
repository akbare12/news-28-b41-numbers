[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/akbare12/news-28-b41-numbers/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/akbare12/news-28-b41-numbers/reward.svg)](https://make.fun/bounty/news-image-20261128)

# The World in One Day — Saturday 28 November 2026

One image summing up the world's news of Saturday 28 November 2026, as a
newspaper front page: a giant serif date title, a six-number stat strip,
a region bar, an exact-time UTC strip, three heroes, twelve cards, a
numbered world map, 28 ALSO items, and a red-bordered DATE CHECK.

## The day in three heroes

1. **Kunar school blast** — 10 killed, 110 injured at a school in Andar
   Ser, outside Asadabad, at about 10.00am local (05:30 UTC).
2. **Taiwan nine-in-one** — KMT 11 mayors, DPP 10, IND 1; Chiang Wan-an
   re-elected Taipei mayor with 781,312 votes (53.72%); the nuclear
   referendum passes, Yes 7,434,677 (61.99%).
3. **Russia claims 1,246 drones downed** — labelled CLAIM, not verified
   independently; Kyiv says 162 Russian drones were launched, 141 downed.

## Cards 4–15

Victoria (Labor out after 12 years), Myanmar wedding strike (21 dead),
Black Friday ($13.1bn online), Tirana student protest (30 hurt),
Netanyahu–Eisenkot rotation offer, Algeria local elections, Marsa Virgo
seized (19 crew in the citadel), Kamchatka M6.7, LA quake M5.0, ITLOS
Falklands vote 18–3, Macy's 100th parade, Crete rescues (~1,000).

## How sure

Every story carries a literal badge: **C** = confirmed (2+ outlets),
**R** = reported (1 outlet), **CL** = claim (one side, unverified).
The DATE CHECK box lists stories that are NOT 28 November (Merkury
22 Nov, Malinin WR 114.81 on 27 Nov, Kuwait summons Iran envoy 26 Nov,
Bundestag €556bn 27 Nov, Mackenzie verdict 27 Nov) and what is not yet
here (Spain election, OPEC+, Qatar GP, Davis Cup final — all 29 Nov).

## Layout

- Kicker "THE WORLD IN ONE DAY", then the date title in giant serif —
  "Saturday" in ink, "28 November 2026" in red — the largest text on the
  page. Below it a red italic deck line naming the three heroes.
- Stat strip: `1.246` drones claimed · `110` injured in Kunar ·
  `$13.1BN` Black Friday · `18–3` ITLOS · `12 YEARS` Labor rule ends ·
  `53,7%` Chiang.
- Region bar (8 regions, 43 stories): Americas 11, Europe 7, Asia 7,
  Middle East 5, Sport 5, Africa 3, Oceania 2, Markets 3.
- UTC strip, all exact times: 05:30 Kunar · 06:30 Marsa Virgo ·
  13:15 Kamchatka · 13:30 Macy's · 16:21 Taiwan final · 17:30 LA quake ·
  22:13 Palmeiras.
- Three heroes side by side with art on top, headline, deck, WHY IT
  MATTERS, and a source line. Twelve cards below with art, a literal
  C/R/CL badge, and a source per card.
- The world map sits at the top-left of the cards block: dotted tan
  continents with 15 numbered pins placed on the real cities. The ALSO
  list (28 items) and the red DATE CHECK box close the page, with the
  HOW SURE legend and a sources footer at the bottom.

## Sources

AP, Reuters, AFP, CNN, BBC, CNA, USGS, UKMTO, NBS, Adobe, APS, ANIE.
All facts are from 28 November 2026 or first reported that day; anything
from another day is in the DATE CHECK box, never in the stories.

## Run

```sh
python3 gen.py        # renders entry.png (1024x1024, < 1 MiB)
python3 main.py       # copies entry.png to $MAKEFUN_OUTPUT_DIR
```

`main.py` is stdlib-only (os + shutil) and copies the image directly with
`shutil.copyfile`, so the grader's stdlib-only run works. `gen.py` uses
Pillow at build time only.

## Verification

- `python3 gen.py` asserts the template (6 stats, 7 UTC times, 43
  stories, 12 cards, 28 ALSO items, card art ≥40% of card height, pins
  on their real cities) and prints the PNG size.
- Stdlib-venv simulation: a venv without Pillow, a different working
  directory, an empty output directory, and a read-only copy of the repo
  — `main.py` must exit 0, the output sha256 must match `entry.png`,
  and the output mode must be 0644.
