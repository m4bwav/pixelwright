# Blocks and size ladders

Back to [pixelwright-make](../SKILL.md).

- Block for a voxel or block game: paint one 4N x 3N cross sheet (top over front; left, front, right, back across;
  bottom under front), then `pxw.py cubenet net.png outdir` writes the six faces, a seam ratio for all 12 folded
  edges (above 2.5 is a hard edge, usually a face drawn mirrored or turned) and an isometric `preview.png`.
- One item at several sizes (16, 24, 32): redraw each size, never resize the finished one. `pxw.py ladder i32.png
--draft 16 24 --outdir d` gives palette-snapped starting points to redraw; `pxw.py ladder i16.png i24.png i32.png
--sheet s.png` then checks no size adds a colour the largest lacks and the silhouettes agree (IoU 0.8).

- Isometric furniture and rooms from boxes: write them as JSON parts (`name`, `at` [x, y, z], `size` [w, d, h] in
  tiles, optional `item` and `color`; x runs down-right on screen, y down-left, z up) and run `pxw.py isoorder
  parts.json --out sheet.png`. It prints a back-to-front order for each quarter turn and the pixels that order gets
  wrong against a depth test. Sort only parts that share pixels: an order forced on parts that never meet on
  screen can drag a third one to the wrong side. A ring of parts, or two that cut through each other (a drawer
  front sunk into its cabinet), has no right order: keep a depth per pixel there, or cut a part in two.
- Whole items as finished sprites: `isoorder room.json --items`, with the character as one more box. An item that
  comes out both behind and in front of the character (a court with its hoop, a bed with a canopy) has to ship as
  two sprites, the floor part and the tall part. Check all four turns; a fault can show at one of them only.
  Trust `wrong_px` 0 for boxes; the tool knows nothing of a drawing that leaves its box.
- `ok: true` and exit 0 mean only that `wrong_px` is 0 at every turn. Identical boxes, or flat parts overlapping in
  one plane, exit 0 with an arbitrary order, so a script must read `no_order` as well; raise one of the parts a
  little. The other way round, `no_order` also counts overlaps hidden behind a third part, so a listed group can
  sometimes be painted right in another order: look at `--out` before cutting anything.

`--scale 1` on `iso` keeps only half the texels; use `--scale 2` for blocks shown as tiles.
