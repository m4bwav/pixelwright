# 2026-12-17 motion techniques missed, then found

- The first two harvest sessions over the private wallpaper folder judged from `tech` numbers and a frame-timing
  script and never opened the animated pieces. Mark found a spinning moon, a galaxy turning in a tilted disc and
  lava-lamp crystals by eye.
- 1.37.0: `spin` (true sphere renders, unseen seeds: 0.704 of pixels right vs 0.205 for `scroll`), `flow`
  (held-out crystal: 31.3% of pixels change per eighth of a loop vs 35.2% in the real piece), and
  `tech --sheets` (4 frames per animated source plus a red moving-pixel map). A tilted disc is `rotate` with `plane`.
- A top-N list ranked by changed pixels dropped the galaxy (small stars move few pixels), so the fix is sheets
  of every piece, not a ranking. harvestwright L-089 makes looking a rule.
- 10 more effects seen on the sheets wait as `left:` lines (harvest-local/candidates/local-pixelart-motion.md).
