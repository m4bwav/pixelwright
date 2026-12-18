# 2026-12-17 eleven motion effects from the wallpaper study (1.38.0)

- Worked every open line from harvest-local/candidates/local-pixelart-motion.md, plus the rocks and rapids Mark
  pointed out mid-session and a wind-sway miss found on a grid of all 109 animated pieces.
- Built: `foam`, `bolt`, `dissolve`, `wipe`, `relight`, `mirror` (shimmer), `billow` (with `spine`), `stipple`,
  `bokeh`, `sway`; `glint` `scan`; `snow --wobble`; `glitch --split`. Rain was already `pxw.py rain` (skipped).
- Measured against real pieces with a scratch harness (native frames, the moving region, tuned on the left half,
  held out on the right): foam, stipple, mirror, glint scan, billow spine, wipe, sway all beat the nearest
  existing effect; numbers in CHANGELOG C-20261217-40. bolt, dissolve, relight, bokeh, snow wobble and glitch
  split have tests and a contact sheet only: no clean piece was found again.
- Contact sheets caught three wrong first versions the numbers alone passed or missed: foam dashes ran along the
  flow (real ones lie across it), relight snapped the scene into its darkest colour, billow rose from a vent
  where the real plume rolls along a fixed bent path.
- The thumbnail grid of every animated piece (first frame plus red moving-pixel map, 24 per sheet) found the
  rapids, wind sway, a boat wake and a curling wave in one look. Boat wake and curling wave were skipped as
  buildable from existing effects.
