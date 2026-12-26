# `snap` on sheets of repeated parts: what was measured (2026-12-25, 1.54.2)

Item 13 of 2026-12-25-remaining-ideas-queue.md. Programs: 2026-12-25-sheet-bench.py and, for the picture,
2026-12-25-wiki-verify-sheets.py.

## The fault

22 of the 23 misread sheets of the tuning set held one part repeated. A repeating picture has power only at whole fractions
of its spacing, so spacing / 4 or / 6 always looks like a perfectly regular grid, and ten copies of a few edges count as ten
times the evidence. The same rhythm made enlarged sheets come out too coarse: 12 px a cell instead of 3.

## What settles it: one copy

`one_copy` finds the shift under which the drawing falls on itself. The grid is doubted when that copy has runs under 0.6 of
the cells found (over 5% of its runs) and does not give the same cells when it is read alone. Tuning set: 22 of 31 misread
sheets and frame strips caught, 0 of 431 right enlargements lost. Without the second condition 6 are lost, all with rows or
columns that were shifted, softened or filtered.

## Results on sheets that were not used for tuning

| Sheets at their own size, 480 each, share misread | 1.54.0 | 1.54.2 |
|---|---|---|
| figures with outlines | 0 | 0 |
| plain shapes without outline | 31% | 4.4% |
| crops of real pixel art | 9.6% | 2.5% |

| The same kinds of sheets enlarged, share with the exact size | 1.54.0 | 1.54.2 |
|---|---|---|
| hard edges, 339 sheets | 99.7% | 100% |
| JPEG, 339 | 97.3% | 97.3% |
| 43 kinds of damage, 1,536 | 87.4% | 87.3%, 1 lost |

Unchanged: 900 plain enlargements, 340 crops of photos, 360 bent enlargements and 2,451 damaged single sprites. Of 2,244 crops
of pixel art at its own size one more is right.

Flat crops are left out: a flat square looks the same at every size. Some of the real pieces are enlargements themselves.

## Two mistakes on the way

- The first `one_copy` took a big flat shape for a repeat, since it falls on itself when it moves by 8 px. Together with the
  rule for bent grids that cut single warped sprites from 97% to 50% right. 223 tests and three benchmarks had passed; the fourth showed it. Now
  a smaller shift has to match clearly worse (by 0.15) before a larger one counts.
- The copy was compared by the size of its cells only. On a sheet that was stretched unevenly it agrees in their number.

## Open

- A single plain sprite whose steps fit a grid, such as one frame of a waving flag: queue, item 18.
