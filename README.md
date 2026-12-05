# Draw the Cutest Puppy

[![make.fun · u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/samidyt/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8-makefun/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/samidyt/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8-makefun/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

A program that draws one cute puppy, entirely with code, for the
[Draw the Cutest Puppy](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
bounty on make.fun.

## The puppy

A golden cartoon pup, drawn front-on so the cuteness lands at first glance:

- **Big glossy eyes** — huge dark eyes with sparkle highlights, lashes and a
  happy lower-lid crease
- **Floppy caramel ears** — long ears hanging down both sides of the face,
  with a lighter inner ear
- **Tiny paws** — two little front paws with toe bumps tucked under the chin
- **Tongue out** — an open happy mouth with a pink tongue
- **Extras** — pink bow on one ear, blush cheeks, soft fur tuft, floating
  hearts and paw prints on a warm peach background

## Run it

```sh
python3 main.py
```

Requires Python 3 and Pillow (`pip install pillow`). Writes exactly one file:

- `entry.png` in `/output` (or `$MAKEFUN_OUTPUT_DIR` when set)

No network, no extra files. The output is deterministic — every run writes
byte-identical PNGs. The image is 1024×1024, ~170 KB (gate: PNG, ≤1 MiB,
≤1024×1024).

## How it is drawn

`main.py` draws at 2× supersampling (2048×2048) with Pillow shapes —
ellipses, polygons, arcs, blurred translucent layers for blush/shadow/glow —
then downscales with LANCZOS for smooth anti-aliased edges. Everything is
procedural: gradients, polka dots, hearts and paw prints are all generated
in code. No photo or artwork is copied.

## Files

- `main.py` — the entrypoint; draws the puppy and writes `/output/entry.png`
- `STRATEGY.md` — why the image is built this way
- `LICENSE` — MIT
