---
date: 2026-12-05
op: harvest
---
# SLYNYRD Pixelblog: 1.3.0 craft checks

Built from the Script plan sections of the harvest notes (kept outside this repo, in the harvest-slynyrd
workspace under sources/blog/slynyrd-*.md): `ramp --check` shape flags, `ramp --wheel/--desat`, `isolines`,
`isocircle`, `fit --target nes --sprite/--scene`, `flash`, `parallax`, `strike`, `screen`. The blog is all rights
reserved: rules paraphrased, code written fresh. Decisions and held-out fixes are in CHANGELOG C-20261205-1.

Findings worth knowing:
- `hue_ramp` (ramp --base) gives fully saturated darks: `ramp --check` flags `ramp_heavy_dark` and
  `ramp_sat_peak_edge` on its 2a9d8f 9-step ramp. Warnings only; a follow-up could ease chroma on the two darkest
  steps (would change ramp output, so it needs a CHANGELOG reason).
- `pxw.py iso` tiles use 2 px tips; `isolines --tile` now accepts that lattice and the 4 px one.
