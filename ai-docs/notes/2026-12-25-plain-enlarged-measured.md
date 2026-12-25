# `snap` on plain drawings after a smooth enlargement: what was measured (2026-12-25, 1.49.1)

Item 2 of 2026-12-25-remaining-ideas-queue.md. Programs: 2026-12-25-snap-bench.py, 2026-12-25-refit-bench.py and, for the
picture, 2026-12-25-wiki-verify-plain-enlarged.py.

## The idea

A drawing of a few shapes has few edges, and their spacing says more about the shapes than about the pixels. So `refit_size`
does not look at edges. For every size from 12 cells up it keeps the cell centres, joins them by straight lines and
compares with the picture. At the true size a smooth enlargement loses almost nothing; one cell more or less puts the
centres in the wrong places everywhere. The log of the error dips sharply at one size, on both axes.

## Results, exact native size

| Images | 1.48.2 | 1.49.1 |
|---|---|---|
| 900 drawn sprites at 32, 48, 64 px | 72.7, 59.7, 48.7% | 99.7, 100, 100% |
| 192 each, seeds not used for tuning: bilinear | 62.0% | 100% |
| bilinear, JPEG 70 | 62.5% | 99.5% |
| bicubic, JPEG 60 | 69.8% | 97.9% |
| Lanczos | 54.7% | 94.3% |
| nearest, and nearest JPEG 70 | 100, 99.0% | 100, 99.0% |
| 43 kinds of damage, 4,386 images | 70.0% | 80.8% |
| the same on 2,408 images of other pieces | 69.1% | 75.3% |
| 16 enlargements of four fresh drawings, JPEG 70 | 0 | 15 |

No image of the 6,794 damaged ones that was right before is wrong now. Native crops misread (1.7 to 4.2%), crops of
paintings read as a grid (1.6 to 2.1%) and the 12 raw renders are unchanged. `refit_size` finds nothing in 600 native
crops and 1,285 crops of paintings.

## The limits and why

- Dip of 0.35 in the log error against the sizes 2 and 3 away, on both axes. The nearest sizes are left out, because the dip
  is a cell wide on small pictures. On native art, paintings and renders nothing passes 0.3.
- What straight lines lose must stay under 0.15 of the colour spread inside the cells. Smooth enlargements lose at most 0.1,
  hard cells 0.24 and up; those belong to the older detectors, which are exact there.
- At least 12 cells and 3 px a cell.
- It needs the whole canvas. A crop starts inside a cell, and then `pitch_grid` answers as before.

## Tried and dropped

Looking under each found grid for a finer one that also explains the picture: 85 to 88% on the drawn set, but only 4 of 16 on
fresh drawings, and one intermediate version read a real render as 215 x 201.

## Open

- A tree of 36 x 44 at 4.4 times with JPEG 70 is still missed.
- Crops of plain enlargements stay as weak as in 1.48.2.
