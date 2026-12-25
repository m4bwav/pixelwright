# Grid finders: what was measured (2026-12-24, 1.46.0)

Source of the comparison: Retro Diffusion's open benchmark pixel-bench (MIT, 43 kinds of damage, each with the true
grid) and its Pixel Art Fixer (MIT). Both were run in a scratch folder on our own native images; no code was taken.
Damage at strength 1.0. "Exact" means that the native width and height are both right.

## Results

| Set | Inputs | `snap` 1.45 | `snap` 1.46 | Pixel Art Fixer |
|---|---|---|---|---|
| 40 images (half of them used for tuning) | 1,720 | 29.2% | 85.5% | 89.0% |
| 28 images never tuned on | 1,204 | 27.0% | 85.4% | 88.1% |

Pixel Snapper reached 3.6%, unfake 4.1% and a plain guess 2.3% on the first set. Within one pixel of the right size, on
the second set: 30.6%, 89.4%, 92.0%.

By kind of damage, second set (percent exact: 1.45, 1.46, fixer), only where the last two differ by more than 5:

| Damage | 1.45 | 1.46 | fixer |
|---|---|---|---|
| warped blur | 0 | 0 | 96 |
| blocks of uneven size | 11 | 18 | 93 |
| warp | 0 | 36 | 100 |
| jitter | 57 | 64 | 100 |
| softened grid | 11 | 36 | 61 |
| native anti-aliasing | 0 | 89 | 100 |
| not square | 86 | 89 | 96 |
| resized several times | 36 | 71 | 64 |
| clean enlargement | 75 | 100 | 82 |
| scaled down and up | 7 | 100 | 79 |
| heavy JPEG | 0 | 100 | 75 |
| screenshot | 0 | 89 | 43 |
| painterly | 86 | 82 | 21 |

Drift (7%) and everything at once (0%) defeat both.

## Images without a benchmark behind them

- 12 raw 1024 px model renders: 7 unchanged. Difference between the render and its snapped copy enlarged again (lower is
  better): 12.9 to 7.6, 17.3 to 5.5, 17.3 to 11.1, 12.7 to 8.6, and one worse, 11.8 to 13.3.
- Eight generated item sheets: unchanged.
- 254 images without a grid (backgrounds, portraits, title pictures, tile sheets, native sprites): 253 unchanged. The
  one that changes is a tile sheet that the old detector misread too.
- "Unchanged" means the same as 1.45, not right: with its defaults `snap` halved 10 of 12 finished sprites in both versions
  (2026-12-25-remaining-ideas-queue.md, item 1).
- Small pieces (16 to 64 px) cut from native sprites, with `--pitch-fallback off`: 1 of 724 changed. Enlarged 2 to 8 times, half of them smoothly, the
  right size comes out for 85% at 16 px, 96% at 24 px and 98% or more from 32 px up; the old detector stays at 50%.
- About 0.7 s more on a 1024 px render.

## Why the old detector missed so much

It counts hard colour steps, which a blurred or compressed enlargement no longer has, and it tries scales in steps of 1%.
Over 192 cells such a step is off by almost two cells at the far end, so a clean 4x or 6x of a wide sheet read as 2x.

## What the new one needs, each found on a real miss

- Second differences as well as first ones: a smooth enlargement has no steps but still has kinks.
- Short windows as well as the whole length, for a grid that drifts.
- The contrast test (cells at the best offset against the worst). Strength of repetition alone picks multiples.
- Multiples of 2, 3 and 4 tried at the end: renders at about 29 px a cell were halved.
- A limit that falls with the number of cells: a 16 px native sprite reaches a contrast of 0.4 by chance.
- A limit on the colour spread left inside the cells: a sprite sheet has a lattice too, and its cells hold drawings.

## Tried and dropped

- Adding up the harmonics of a frequency: 50% exact, picks multiples.
- Contrast measured on each third of the image, for warped grids: no gain (85.8 and 85.5 against 85.9 and 85.5).
- Keeping the old grid when the new one is merely close: lowers the hit rate.

## Open

- Warp and uneven blocks need local pitches. Closed for warp in 1.50.0: 2026-12-25-bent-grids-measured.md.

## Block colour (2026-12-25, 1.46.1)

On grids that are exactly right the fixer's colours lay nearer the original: 2.0 against 2.6 (CIELAB). Ways to fill a
cell, on 387 damaged pieces with the true grid given; share of pixels wrong after locking to the right palette:

| Inner part | commonest colour | median | mean |
|---|---|---|---|
| 60% | 13.2% (1.46.0) | 12.6% | |
| 40% | 12.0% | 11.7% | |
| 30% | 11.1% | 11.0% (1.46.1) | 11.2% |
| 20% | 10.7% | | 10.7% |

The median of 30% was taken over the 20% ones because it holds up better under noise. On warped grids, where the cell
edges are walked, the old fill is better (colour difference 1.9 against 2.4) and stays. Afterwards: 1.5 against the fixer's 2.0.

A cell coloured by the larger of two colour clusters inside it (k-centroid) left 14.9% of pixels wrong. Not used.

## A second look behind big shapes (2026-12-25, 1.48.1)

The search takes the strongest spacing. On a sprite of a few large shapes that is often the distance between the shapes,
which leaves under 12 cells and is refused. Exact native size on 900 drawn sprites of 4 to 9 shapes, smoothly enlarged
4.4, 6.4 and 9 times, with and without JPEG:

| Native size | 1.48.0 | 1.48.1 |
|---|---|---|
| 32 | 63.7% | 72.7% |
| 48 | 46.0% | 59.7% |
| 64 | 35.3% | 48.7% |

- Leaving wide spacings out from the start gives the same gain but misreads 3 of 724 native crops as 2 to 2.4 px a cell
  (1 before). Hence the second look with a floor of 3 px.
- It runs only when the wide cells hold drawings. A real render with 29 px cells, 11.6 of them across, is flat inside
  (colour spread 0.005 against 0.19 for the simple sprite), and without this condition it was halved. That costs 3 to 5
  points on the drawn sprites.
- 570 crops of paintings (128 to 400 px): 4 read as a grid before, 5 now.
- Benchmark: 85.5% and 85.4%, unchanged. Its images have detail everywhere, so it does not show this fault.
- Open: two in five to one in two of such simple sprites at 48 px and up still fails. `--scale` settles those by hand. Closed
  in 1.49.1: 2026-12-25-plain-enlarged-measured.md.
