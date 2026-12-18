# Pixel-art techniques harvest, 2026-12-17

Source: a private folder of pixel-art wallpapers (168 files, sorted out by photowright `pixelart`). No file
names or images from it are kept here. `pxw.py find --study` wrote 405 native frames; `pxw.py tech` measured them.

## Corpus numbers (1.34.0 measure: 134 source pictures, 36 set aside with over 256 colours)

| Measure | Median | Range |
|---|---|---|
| colours | 51 | 1 to 256 |
| colours covering 90% of pixels | 12 | 1 to 166 |
| hue shift end to end in a ramp | 3.7 deg | -22.8 to 21.9 |
| dither (2x2 checker share) | 0.006 | 0 to 0.176 |
| AA share | 0.14 | 0 to 0.56 |
| mean cluster size | 9 px | 1 to 764 |

Outlines: none 108, partial 22, single dark 2, selout 1. Most pictures are full scenes, not cut-out sprites,
so "outline" here means the edge against the most common colour; the low outline counts reflect that.

## Ledger

| Technique | Evidence | pixelwright has | Verdict |
|---|---|---|---|
| Hue-shifted ramps | median 3.7 deg end to end | `ramp` makes and checks them | no build |
| Dither | rare (median 0.006); strong in 1-bit pieces | `make --dither`, `palette` | no build |
| Selective outline | 1 found; old rule needed darker > 0.6 on every edge | `clean --outline selective` | fix the measure (built) |
| Tight palettes | 12 colours cover 90% | `palette --colours` | no build |
| Per-step hue shift | median step 6.2 / 6.8 deg (two halves), about 15% of steps over 20 | `tech` `hue_step` (1.36.0) | adopt (built); artwright 0.12.5 names the usual step |
| GIF timing | 109 animated: median 80 ms a frame, 87 even-timed, 5 with long holds | animate defaults to 12 fps | note, no build |
| Best-example lists | 4 of 5 slots taken by frames of one GIF; blank frame top "tight palette"; photo top "AA" | - | fix the measure (built) |

## Settled in the second session

Both open questions are closed: `tech` now measures the hue step per ramp step, and GIF timing matched the existing 12 fps default. Harvest ledger: harvest-local (items pixelart-hue-step, pixelart-gif-timing).

## Third session: motion effects

Every motion line is worked (1.38.0); see the ledger in harvest-local (items pixelart-rapids through pixelart-wind-sway) and `log/2026-12-17-motion-effects-2.md`. Method that worked: a grid of every animated piece with a red moving-pixel map, then a held-out measure per effect against its real piece and the nearest existing effect, then a contact sheet.
