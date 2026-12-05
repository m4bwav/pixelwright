---
date: 2026-12-05
op: docs
---
# Wiki Effects Catalog, sections 11 to 20

Added breathe, cycle-mirror, shadow (hop is script-side), nineslice, carve then stack, pixelize, ladder drafts, iso + isocircle, tutorial card, strike (frames drawn by the script, pxw reads phases). Catalog now has 20; the first ten GIFs rebuilt byte-identical.
Gotchas: cycle-mirror takes a sheet JSON ({image, frames[x,y,w,h]} is enough); carve on a 16 px view gives 12x12 slices, 16 of them; shadow's ellipse is sized off the base (the stem), so --width ~2.4 for a mushroom; strike inferred AASSFR for six frames; `--keep` keeps the temp work folder. No pxw bugs found.
Skipped: buildup/assemble/collapse (brief/plan formats not documented in the animate references), dirs, tileset, make, squash.
