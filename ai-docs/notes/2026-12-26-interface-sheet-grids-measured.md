# `snap` on generated interface sheets: what was measured (2026-12-26)

## Summary

Item 15 of 2026-12-25-remaining-ideas-queue.md, ruled out. A model draws the parts of one sheet with different cell sizes, so one
size for the whole sheet cannot be right. Program: 2026-12-26-interface-sheet-grids.py. The recipe gives `--scale`, which is known from the layout, and now says why.

## Sheets

15 sheets of 1,024 x 768: a drawn layout of 16 parts on 256 x 192, enlarged four times, restyled by FLUX.2 Klein 4B (distilled,
4 steps, cfg 1) as oak, science fiction and candy. Two layouts:
- even: boxes on multiples of 4 px with outlines of 2 px (9 sheets)
- odd: boxes shifted by up to 3 px, outlines of 1 px (6 sheets)

The right answer by construction is 4 px a cell.

| Layout | `snap` without `--scale` |
|---|---|
| even | 8 px on 7 sheets, 8.1 and 6.8 px (bent) on 2 |
| odd | 4 px on 4 sheets, 4.2 and 5.9 px (bent) on 2 |

- A layout on multiples of 4 px has all its boxes on an 8 px grid as well; that is what `snap` finds, and the round icons lose
  half their detail. A layout with odd positions avoids it.
- Each part read alone: on all nine even sheets the coin and the orb give 4.0 px, while the square icon between them gives 5 to 19 or
  no grid. Wood mostly gives none.
- 1.51.0 gives the same answers. The first sheets, on which it found no grid at all, came from another model (FLUX.3 Klein); they are
  gone, and that model was not run again, so why it found none there is not known.
