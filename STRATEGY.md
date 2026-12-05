# Strategy — Draw the Cutest Puppy

## What the judge rewards (in order)

1. Cuteness at first glance
2. Craft — composition, colour, detail
3. Originality
4. Fit to the theme

## How the image is built to win on those

- **First glance (the whole game).** One big puppy face fills the frame,
  front-on, eyes at the upper third. Nothing to decode: giant glossy eyes,
  floppy ears, tongue out. A viewer says "aww" before reading any detail.
- **Craft.** Warm peach gradient + soft glow, 2× supersampling with LANCZOS
  downscale so every edge is smooth. Deliberate colour story: golden fur,
  caramel ears, cream muzzle, pink accents (bow, tongue, blush, hearts) —
  warm and coherent, no clashing colour.
- **Detail where it counts.** Sparkle highlights in the eyes, lashes, blush,
  fur tuft, toe bumps on the paws, floating hearts and paw prints in the
  background. Detail is layered around the face, never competing with it.
- **Originality.** A chibi front-portrait with the paws tucked under the chin
  and a bow — a character, not a generic side-profile dog. No text: the
  cuteness is shown, not explained (the judge's brief says explanation
  doesn't count).
- **Fit.** Unmistakably one cute puppy, drawn entirely with code.

## What was deliberately avoided

- Text in the image (judge reads it, but it adds nothing to cuteness).
- A realistic style (hard to beat on charm with procedural drawing; a clean
  cartoon reads cuter and more intentional).
- Busy backgrounds (the face must own the frame).

## Verification

- `main.py` runs cleanly, writes only `entry.png`, no network.
- Output: PNG, 1024×1024, ~170 KB — inside the gate (≤1 MiB, ≤1024×1024).
- Deterministic: two runs produce byte-identical files (fixed random seed),
  so the grader's two runs agree.
- Three build passes: first full draft, then fixes from viewing the render
  (bigger floppy ears, rounded fur tuft instead of cat-like spikes, paws
  with toes instead of bowl shapes, narrower tongue), then removal of a
  forehead blaze that left a visible ring.
