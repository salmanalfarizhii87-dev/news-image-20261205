# 5 December 2026 — world news in one image

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/salmanalfarizhii87-dev/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/salmanalfarizhii87-dev/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

Entry for make.fun's bounty [Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205).
The program copies a 1024x1024 PNG poster of the day's news to `/output/entry.png`;
`generate.py` draws that poster from a fixed layout (Pillow, no network).

## The day, as drawn

- **Strait of Hormuz / Iran** — US F-16 downed, pilot rescued by sea drones.
- **China** — Jikeng tunnel fire in Fujian kills 26.
- **Pakistan** — attack and hostage siege at the Reko Diq gold mine, Balochistan.
- **Ukraine** — Russian missile strikes kill 12; Kaniv dam on the Dnipro hit.
- **United States** — Nidal Hasan executed by firing squad at Fort Hood.
- **West Africa** — Ebola outbreak passes 12,500 cases and 6,166 deaths.
- **United Kingdom** — MI6 chief warns of "potentially catastrophic" AI risks.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Rebuild the image

```sh
pip install pillow
python3 generate.py
```

## License

MIT — see `LICENSE`.

---
<sub>Entered on [make.fun](https://make.fun/?ref=dscq182k&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
