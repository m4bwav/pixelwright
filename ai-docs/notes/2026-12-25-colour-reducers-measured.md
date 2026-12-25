# Reducing and matching colours: what was measured (2026-12-25, 1.48.0)

Prompted by two tool pages of Retro Diffusion (colour reducer, palette converter). Nothing of theirs was run.

## Reducing: 68 native sprites and crops, colours taken from each
Error is the OKLab distance x 100. "Off" is a distance over 8, "hue moved" is the rule of `palette --hue-gate`,
"accents lost" counts pixels far from every common colour that end up off.

| Colours | Way | mean error | off | hue moved | accents lost |
|---|---|---|---|---|---|
| 8 | median cut (default) | 5.9 | 28% | 8.2% | 59% |
| 8 | merge | 4.4 | 31% | 15.2% | 50% |
| 8 | cluster | 3.6 | 21% | 10.3% | 61% |
| 16 | median cut | 3.0 | 10.4% | 3.8% | 21% |
| 16 | merge | 1.8 | 8.3% | 6.6% | 12% |
| 16 | cluster | 1.3 | 3.6% | 2.8% | 21% |
| 24 | median cut | 1.6 | 4.6% | 1.3% | 4% |
| 24 | merge | 0.8 | 1.1% | 2.3% | 2% |
| 24 | cluster | 0.5 | 0.4% | 0.6% | 3% |

On 18 snapped model renders the order is the same. Hue counted once turned a face grey (4.2% hue moved at 16 colours);
2 and 3 times cost accuracy. Full pixel counts instead of their root lose more accents (24% against 21%).
A 1024 px picture takes about 1 s with cluster and median, 11 s with merge.

So the claim "weights hue so small accents keep their colour" holds for hue, not for accents: `merge` is best there.

## Matching a fixed palette: keeping the light steps, ruled out
Each source colour was given the palette colour that stays near it and keeps the light and hue step to every colour it
touches. 40 sprites, four palettes; share of visible steps that vanish, nearest match against this:

| Palette | nearest | keeping steps |
|---|---|---|
| PICO-8 | 12.4% | 6.9% |
| Sweetie 16 | 12.5% | 10.0% |
| Endesga 32 | 6.1% | 5.2% |
| Game Boy | 27.2% | 23.6% |

By eye it is worse: brown hair turns crimson on PICO-8, a green goblin yellow on Endesga 32. Nearest match stays, and
`--hue-gate` reports where it goes wrong.
