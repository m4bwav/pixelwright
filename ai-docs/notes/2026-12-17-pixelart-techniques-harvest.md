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
| Best-example lists | 4 of 5 slots taken by frames of one GIF; blank frame top "tight palette"; photo top "AA" | - | fix the measure (built) |

## Not settled

- artwright-pixel's critique says ramps hue-shift "up to about 20 degrees a step". `tech` groups colours into
  30-degree hue families before measuring, so it cannot test that rule; no artwright change from this run.
  A per-step measure along a ramp would be the next build if the rule is to be checked.
- GIF frame counts and timing were not measured (`find --study` keeps frames, not durations).
