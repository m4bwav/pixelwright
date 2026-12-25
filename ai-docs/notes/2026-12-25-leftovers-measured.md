# Four leftovers: what was measured (2026-12-25, 1.50.1)

Item 4 of 2026-12-25-remaining-ideas-queue.md. Programs: 2026-12-25-leftovers-bench.py and, for the pictures,
2026-12-25-wiki-verify-rim-feature.py.

## `tilecheck`: a seam on an almost flat tile that wraps

The seam is the step across the border over the mean step inside. On an almost flat tile the mean is near zero, so a few
speckles at the border pass the limit. Now a seam also has to look like one: 3 or more changed pixels side by side, or
steps larger than on nearly every other line of the tile.

| Texture, 240 tiles each | wraps, called a seam before and now | does not wrap |
|---|---|---|
| flat with speckles on 0.5%, 1%, 2%, 4% | 33, 31, 20, 14% and 3, 3, 6, 7% | 32, 33, 32, 24% and 6, 7, 10, 14% |
| few big shapes, stones | 19, 25% and 19, 24% | 68, 78% and 68, 78% |
| grass | 5% both | 26% both |
| bricks, planks | 100, 90% both | 45, 50% both |

On the flat ones that do not wrap there is nothing to see either: speckles do not line up with anything. Open: bricks and
planks with a joint on the border are called seams although they wrap, because the joint is a strong step at that line.

## `halo`: a rim two pixels wide

The test asked whether an edge pixel is a mix of the background and the pixel inside it. In an even rim of two pixels that one
is the same mix. The new test looks two pixels in and wants both to be a mix. It counts only where it explains more of the
edge than the old one, so the results for one pixel stay.

| 351 cut-outs, rim mixed at 35 and 60% | before | now |
|---|---|---|
| as they are, blamed | 4.0% | 4.3% |
| 1 px rim found | 93.7% | 93.7% |
| 2 px rim found | 0.4% | 93.7% |
| of the 2 px rim, removed by `--fix` | | 73%, no sprite pixel lost |

`--fix` also takes the corners of the rim, which have nothing two in to compare with, by the colour of their neighbours.

## `tilevary --mask` with a real edit model

FLUX Klein, distilled, 16 steps, 14 s a tile, on a pebble and a grass tile of 32 px enlarged to 1,024, repainting inside the mask.

- Asked to rearrange the pebbles, it gave the tile back 4 times of 4. The gate says `same_as the base`. Without a model
  `tilevary` makes real variants, so a model is for adding things.
- Moss, a flower and a crack came out well (6 of 6 at the asked place) with the pixel grid kept.
- With `--keep-colours` it brought more than the thing: every pixel comes back slightly off, each colour of the ground in its
  own way, so a flower of 10 pixels changed 1,024 and brought 171 colours, a square visible on the map. Now a pixel within 3
  (OKLab x100) of the base, or of what most pixels of its colour became, stays the base's:

| Asked for | pixels changed before | now | colours that are new |
|---|---|---|---|
| pebbles: moss, flower, crack | 1,024 each | 46, 17, 40 | 46, 13, 16 |
| grass: moss, flower, crack | 1,015, 1,024, 1,024 | 27, 10, 29 | 23, 10, 23 |

At 4 a faint moss on grass was mostly lost; at 2 loose pixels of the ground come along.

## The wiki check that hung

2026-10-24-wiki-verify.py does not hang. Its last step runs all test suites, now about 15 minutes, and it prints only at
the end. It now names every step on stderr, stops one that passes `--limit`, and has `--skip-tests`: 50 s.
