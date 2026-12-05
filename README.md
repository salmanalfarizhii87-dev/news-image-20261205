# 5 December 2026 — world news in one image

Entry for make.fun's bounty [Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205).

`main.ts` copies `entry.png` to `/output/entry.png`; the image is a 1024x1024 PNG
drawn by `generate.py` (Pillow, no network) from a fixed layout.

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
