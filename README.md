# 5 December 2026 — world news in one image

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/salmanalfarizhii87-dev/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/salmanalfarizhii87-dev/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

Entry for make.fun's bounty [Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205).

`main.ts` validates and copies `entry.png` (1024x1024) to `/output/entry.png`.
Every illustration is drawn in code (no bitmaps), so nothing is copied in and the
whole page is reproducible from `generate.py`.
`generate.py` draws the poster deterministically with Pillow: no network, no
randomness, so two runs write the same bytes.

## The page

A newspaper front page for Saturday 5 December 2026: a dark masthead with the
date, a UTC timeline of the day, a six-figure stat strip, three illustrated
leads, eight more illustrated cards in a 4x2 grid, a world map of where it
happened, and a two-column dated "also" list — 27 stories across six continents,
11 of them illustrated with vector art drawn entirely in `generate.py`.

1. **The Gambia** — 1.1m voters drop marbles into drums; Barrow seeks a third term.
2. **Strait of Hormuz** — a US F-16 goes down; the pilot is pulled from the sea.
3. **Fort Hood** — Nidal Hasan executed by firing squad, the first US military execution since 1961.
4. **China** — Jikeng tunnel fire in Fujian kills 26.
5. **Pakistan** — attack and hostage siege at the Reko Diq gold mine.
6. **Ukraine** — missile strikes kill 12 and hit the Kaniv dam on the Dnipro.
7. **UK** — MI6 chief warns of "potentially catastrophic" AI risk.
8. **Saudi Arabia** — a Houthi missile aimed at Riyadh is intercepted.
9. **United States** — Trump names Mike Waltz White House press secretary.
10. **Markets** — Bitcoin slides to $42,000, its lowest since 2024.
11. **India** — SpiceJet suspends scheduled flights for six days.
12. **Lebanon** — Hezbollah blocks roads over disarmament.
13. **Haiti** — Salvadoran troops secure Port-au-Prince facilities.
14. **Europe** — England seal a 2027 Women's World Cup place.
15. **Venezuela** — the Coromoto Mass turns political as a bishop calls for elections.
16–27. Mangione's sentencing request, Nvidia's failed financial controls, Man
United's blocked team bus, Hadjar's maiden F1 pole, Chelsea 3-0 Liverpool,
Serbia halting arms exports to Israel, the Zaporizhzhia repair ceasefire, the
Channel crossings, Indiana's measles death, Greece's cyberattack, Marlyne
Barrett's death, and Trump's pardon of Billie Holiday.

A date-check strip at the foot lists what was checked and left out because it
did not happen on 5 December.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Rebuild the image

```sh
pip install pillow
python3 generate.py
```

`data/ne_110m_land.geojson` is Natural Earth 1:110m land (public domain),
used only to draw the map.

## License

MIT — see `LICENSE`.
