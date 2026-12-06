# The Sunday Ledger — Sunday 6 December 2026

A make.fun news-image entry: one image summing up the world's news of
Sunday 6 December 2026. The program (`main.ts`, Node 22, standard library
only) copies the repository's `entry.png` to `/output/entry.png`.

## Layout

A fresh design — not the earlier "World Herald" template. One cohesive
palette runs through every section: warm ivory paper, deep pine ink, a
single burnt-terracotta accent, deep teal for the map. All icons are flat
SVG in one thin-stroke style (1.5 px, round caps).

- **Masthead** — "THE SUNDAY LEDGER", Sunday 6 December 2026.
- **Lead** — Nidal Hasan executed by firing squad at Fort Hood.
- **Heroes** — the Saudi–Houthi war, the Reko Diq siege ending, Bondi one year on.
- **Numbers strip** — BTC, ETH, Reko Diq toll, Gambia voters, Hadjar's pole.
- **The day in brief** — 10 stories, all verified against primary sources
  for 6 December 2026 (see `scratch/AUDIT.md`).
- **World map** — 11 pins placed from the equirectangular projection in
  `gen_map.py` (Natural Earth 110m land); Geneva was left unpinned because
  it sits 6 px from London on this map.
- **Timeline (WIB)** + **DUE TODAY** chips + sources footer with a
  "NOT TODAY — checked and left out" list.

## Files

- `main.ts` — entry program (copies `entry.png`).
- `index.html` — the front page source; rendered to `entry.png`.
- `entry.png` — the entry image, 1024×1024, deterministic (two renders
  byte-identical, verified by `render_news06.py`).
- `gen_map.py` — builds `map.svg` from Natural Earth 110m land GeoJSON.
- `render_news06.py` — renders twice, checks determinism, size and pins.
- `shoot06.mjs` — headless-Chromium screenshot helper.
- `scratch/AUDIT.md` — every story verified against a primary source,
  plus the 17 stories checked and dropped for wrong dates.

## Verification

- `python3 render_news06.py` — map built, two renders byte-identical,
  entry.png 1024×1024 and under 1 MiB, worst map-pin error 0.18 px.
- `mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts` — copies entry.png.

## License

MIT — see `LICENSE`.
