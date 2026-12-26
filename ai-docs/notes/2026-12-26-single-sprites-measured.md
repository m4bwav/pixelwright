# `snap` on single plain sprites: what was measured (2026-12-26, 1.54.4)

## Summary

Item 18 of 2026-12-25-remaining-ideas-queue.md. Program: 2026-12-26-single-bench.py. A cut-out sprite in few colours is at its own size
when most straight pieces of its edges, or nearly all the steps in one direction, are much shorter than the cells that were found.

## What was tried

- Edges off the lines of the grid (the idea in the queue): 0% on hard enlargements, 29% or more on nearly every misread sprite. But a
  render with wavering cells, cut out and reduced to 16 colours, has 15 to 78%. Not enough alone.
- Runs along rows under 0.6 of a cell (used for sheets): 0 for half of the misread sprites.
- Corners on neighbouring pixels: 0.9 and more for own size, but up to 0.95 for renders.
- Straight pieces of the edges under 0.6 of a cell: this one. The most seen on 3,600 wavering renders, by cell size: 0.43 at 2 px, 0.47
  at 3, 0.60 at 3.5, 0.64 at 5, 0.78 at 9. The limit lies just above that line. One fixed limit cost 3% of the renders of figures.
- That share missed the very flag named in the queue: it waves by 2 px, so its steps all go one way and the long runs between them hide
  them in the average (0.27 to 0.43). Hence the second share: only pieces under 1.5 cells, each direction alone, at least 6 of them. It is
  1.0 on most drawings at their own size and at most 0.96 on 3,400 renders with cells of 2.3 px or more. Below 2.3 px it says nothing.

## Limits of the check

- Only with hard alpha, some transparent ground and up to 64 colours.
- Not on bent grids: a warped copy and a waving flag can be the same picture.
- A cut-out sprite only: a picture without steps of one pixel gets no verdict, since it is an enlargement. Under 4% counts as none.
- It comes after the check of one copy. Before it, an enlarged sheet that was read too coarse would have come back enlarged instead
  of at the size of its copy. The unit test of the sheets showed the order; the sheet benchmark cannot, since it puts every enlarged
  sheet on a solid ground.

## Results on seeds that were not used for tuning (20000 to 20059)

| Drawings at their own size, 420 each, share misread | 1.54.3 | 1.54.4 |
|---|---|---|
| plain shapes | 23.1% | 0 |
| waving flags | 18.3% | 1.7% |
| flags that wave by 1 to 3 px | 53.3% | 11.0% |
| outlined figures | 17.1% | 2.6% |

| Enlarged, share with the exact size | 1.54.3 | 1.54.4 |
|---|---|---|
| hard edges, 3,611 pictures | 92.4 to 100% | the same |
| along bent lines, 2,160 | 0 to 75% | the same |
| wavering cells, 16 colours, 720 each: plain shapes | 88.5% | 88.3% |
| flags, outlined figures | 94.0%, 97.9% | the same |
| flags that wave by 1 to 3 px | 77.6% | 76.4% |

Sheets of plain shapes at their own size (2026-12-25-sheet-bench.py, 480): 4.4% to 0.4%; crops of real pixel art 2.5% to 2.1%.

## Open

- Flags that wave by a pixel or two: one of nine is still shrunk. They have under six steps in a direction, or cells under 2.3 px were found.
