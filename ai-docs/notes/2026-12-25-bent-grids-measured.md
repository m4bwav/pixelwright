# `snap` on grids that bend or drift: what was measured (2026-12-25, 1.50.0)

Item 3 of 2026-12-25-remaining-ideas-queue.md. Programs: 2026-12-25-bent-bench.py and, for the picture,
2026-12-25-wiki-verify-bent.py.

## The idea

In a warped enlargement each row still has an even rhythm, only shifted against the next row. Adding up colour changes over
all rows, as the older detectors do, smears that rhythm out. So `bent_grid`:

1. thins every edge to its strongest pixel and adds up the power spectra of single rows and columns, where a shift does not
   count. The peak is the spacing.
2. finds the course of the lines: the smoothest path of phases from row to row that keeps the edges on them, and for cells
   that grow or shrink a walk in half-cell steps that may change its pitch slowly.
3. pulls the picture straight along those lines and reads it like an even grid.

`_bent_wins` compares it with the even grid. Every other result stays byte for byte.

## Results, exact native size

| Images | 1.49.1 | 1.50.0 |
|---|---|---|
| 43 kinds of damage, 4,386 images (used for tuning) | 80.8% | 87.6%, 4 lost |
| the same on 2,408 images of other pieces | 75.3% | 83.2%, 2 lost |
| warp, other pieces | 20% | 89% |
| warped blur | 0% | 84% |
| drift | 27% | 70% |
| blocks of uneven size | 14% | 57% |
| painterly | 55% | 80% |
| softened grid | 38% | 73% |
| 90 fresh drawn sprites, waving lines | 7% | 97% |
| 90, drifting cells | 1% | 50% |
| 90, both at once | 0% | 14%, 41% within one cell |
| 90, straight lines | 100% | 100% |

An older run of Pixel Art Fixer on another selection of the benchmark had 100% on warp, 96% on warped blur, 93% on uneven
blocks and 7% on drift.

Left alone: 608 crops of pixel art at its own size, 1,473 crops of paintings, 900 plain enlargements (the size, 99.7 to 100%)
and 11 of 12 raw renders. The twelfth, an archer with 9 px cells, went from 67 x 66 to 114 x 114 and is right now: the bow
string and the arrow tip are whole. Time: about twice as long, 2 to 3 s more on a 1,024 px render.

## Sheets of native sprites

A sheet has a rhythm too, from its layout and from outlines at the same place in every cell, and lines that may bend fit
almost anything. The first version changed 52 of 144 sheets that 1.49.1 returned as they were, and no set of single
sprites showed it. What tells them apart is detail narrower than a cell. An enlargement has next to none:

| Peaks under half a cell wide, as a share of those under two cells | median | 95% |
|---|---|---|
| 116 sheets misread | 0.28 | 0.62 (lowest 5%: 0.10) |
| warp, warped blur | 0.01, 0.03 | 0.07, 0.05 |
| drift, jitter, uneven blocks | 0 | 0.01 |
| painterly, cells of 6 px and up | 0.15 | 0.20 |

So a picture that would otherwise come back unchanged has to stay under 0.08 (0.03 when empty bands run between its
parts, 0.25 for wide cells that fit well). Now 0 of 264 sheets change that did not before.

## Tried and dropped

- Taking a finer spacing than the strongest one when its lines fit better: drifting lines that close together reach any
  edge. It cost 13 jittered images.
- Skipping the look when the picture has detail one pixel wide: rows shifted by a pixel leave the same marks.

## Open

- Lines that wave and drift at once on a drawing with few edges. Wide empty margins say nothing about the cells inside them,
  so the size comes out one cell off.
- 1.49.1 and 1.50.0 both misread some sheets of native sprites as enlarged: 17 of 144, by the first two detectors.
