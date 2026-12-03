# Blocks and size ladders

Back to [pixelwright-make](../SKILL.md).

- Block for a voxel or block game: paint one 4N x 3N cross sheet (top over front; left, front, right, back across;
  bottom under front), then `pxw.py cubenet net.png outdir` writes the six faces, a seam ratio for all 12 folded
  edges (above 2.5 is a hard edge, usually a face drawn mirrored or turned) and an isometric `preview.png`.
- One item at several sizes (16, 24, 32): redraw each size, never resize the finished one. `pxw.py ladder i32.png
--draft 16 24 --outdir d` gives palette-snapped starting points to redraw; `pxw.py ladder i16.png i24.png i32.png
--sheet s.png` then checks no size adds a colour the largest lacks and the silhouettes agree (IoU 0.8).

`--scale 1` on `iso` keeps only half the texels; use `--scale 2` for blocks shown as tiles.
