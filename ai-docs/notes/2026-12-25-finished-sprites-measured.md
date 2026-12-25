# `snap` on finished sprites: what was measured (2026-12-25, 1.48.2)

Item 1 of 2026-12-25-remaining-ideas-queue.md. Programs: 2026-12-25-own-size-bench.py, 2026-12-25-snap-bench.py and, for
the picture, 2026-12-25-wiki-verify-own-size.py.

## The fault was wider than the fallback

| Images at their own size | 1.48.1 right | 1.48.2 right |
|---|---|---|
| 12 finished sprites of 41 to 59 px | 2 | 12 |
| those and 90 drawn ones, 24 to 96 px | 50 | 101 |
| 56 crops (48 and 80 px) of 28 other pieces, not used for tuning | 27% | 98% |
| 600 crops of 16 to 64 px of 30 pieces, `snap-bench --natives` | 45% | 97% |

On plain drawings of 96 px the two grid detectors misread 21 of 40, the run-length fallback only 2. Two of the 30 pieces
turned out to be enlargements themselves and make up part of the last 3%.

## What tells a finished sprite from an enlargement

In an enlargement nothing is narrower than a cell. Two marks, `one_px_detail`:
- lines: a pixel that differs from both neighbours in the same direction, per hard edge. A blend between two cells lies
  between them and does not count.
- corners: hard corners that have another corner on the next pixel, as in the steps of a drawn curve.

| | lines, 5% to 95% | corners, 5% to 95% |
|---|---|---|
| finished sprites | 0.09 to 0.43 | 0.05 to 0.87 |
| clean, fractional, drifting enlargements | 0 | 0 |
| JPEG | 0 to 0.17 | 0 to 0.20 |
| WebP | 0.01 to 0.23 | 0 to 0.24 |
| coloured noise | 0.07 to 0.11 | 0 to 0.13 |
| rows shifted by a pixel | 0.01 to 0.04 | 0.59 to 0.77 |
| 12 raw renders | 0 to 0.06 | 0 to 0.04 |

Both have to be over 0.1. One alone fails on the last rows. With 0.06 and 0.05 one more sprite is right and 14 damaged
ones are lost.

## The exception

Strong JPEG and WebP ring, which made 10 of 4,386 damaged images look finished. In all of them the grid leaves 0.2 to 1.1%
of the colour spread inside its cells; on finished sprites the best grid leaves 3.6% or more. So a grid of 12 or more cells
that leaves under 2% wins. After that none of the 4,386 is lost, and 3 of 2,408 on the second set (sharpening, coloured noise).

## The fallback

It is hardly needed since 1.46.0: of 240 jittered enlargements only 5 reach it. It still finds the size of 5 of the 12 raw
renders. It is stricter than the detectors: no runs under 3 px, no second try from 0.12 lines, from 0.4 corners, or from
0.05 and 0.03 together.

## Open

- One drawn sprite of 96 px made of a few big shapes is still read as 19 x 19.
- Pure noise has no flat corners, so it gives no marks and is still snapped to 2 px.
