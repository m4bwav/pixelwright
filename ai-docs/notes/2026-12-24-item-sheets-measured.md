# Item sheets: what was measured (2026-12-24, 1.45.0)

Gap 5 of 2026-12-24-retro-diffusion-public-posts-harvest.md. Material: eight 1024 x 1024 sheets from Z-Image Turbo, 4 x 4
items each (fantasy and space on green, weapons on magenta, food on white; two seeds each), about 20 seconds a sheet. All
eight were clean grids with one thing per cell. The prompt is in the make skill's recipe.md, "Item sheets".

## Snap once or snap each cell
The whole sheet snaps to 10 image pixels per art pixel (7.5 and 8 on the weapons). Cut first and snapped cell by cell, 30
of 128 items land within 5% of that and 67 are more than 10% off (from 1.0 to 16.0). So: snap first, cut after.

## How to cut
On the real sheets, whole shapes and the gutter cut agree on all eight; the equal split slices items on four of them.
Then the 128 item shapes were placed on 4 x 4 grids of 30 px cells, each moved by up to N px, never touching (40 sheets,
640 items per row). Share of items that came out exactly whole:

| Moved by up to | equal split | gutters | whole shapes |
|---|---|---|---|
| 0 px | 1.00 | 1.00 | 1.00 |
| 4 px | 0.90 | 0.95 | 1.00 |
| 6 px | 0.74 | 0.82 | 1.00 |
| 8 px | 0.52 | 0.63 | 1.00 |
| 10 px | 0.32 | 0.50 | 1.00 |

Moves stay under half a cell, where a shape's centre must be in its own cell, so the last column says that nothing is
sliced, not that any sheet will work. `anim` and `dirs` keep their cuts: frames of one subject need the cell, not the shape.

## Background
- Enclosed patches: true gaps lie within 9 of the background (OKLab x 255, median; one 4 px sliver at 11), painted parts
  from 13 up, a green circuit board on green included. The existing `holes` rule cuts at 10.
- On white, 14 of the 32 food items hold a patch of the background colour: egg, bone, melon rind, cupcake, highlights on
  jars, and on one sheet the true gap between two cherry stems. Nothing in the colours tells them apart, so they are
  kept and the items named.
- `--fringe 2` on a coloured background takes the key colour out of the edge (halo share 0.028 to 0.0) for about 1.5% of
  the pixels, outlines intact by eye. On white it stays off.

## Ruled out
- The lone-pixel clean-up of `make`: 38 to 185 pixels a sheet, and by eye mostly details, not noise.
- Comparing outlines only for `alike`: every crate matched every other. With colour and size, one pair of 128 items is
  named, two identical axes (colour distance 0.07; the next pair is at 0.15).

## Not measured
Other image models, 3x3 and 5x5 sheets, and sheets with soft shading that have no pixel grid (`--scale` is there for those).
