# Hexagon tiles: what was measured (2026-12-25, 1.52.0)

Item 6 of 2026-12-25-remaining-ideas-queue.md. Programs: 2026-12-25-hextile-bench.py (tables), 2026-12-25-wiki-verify-hextile.py
(picture).

## Outline

A hexagon drawn with Pillow's polygon leaves 0.6 to 2.4% of the plane uncovered at 16 to 64 px and covers 0.1 to 0.5% twice.
`hex_mask` gives every pixel to the nearest tile centre and settles ties to one side: 0 and 0 at every size tried.

## Ground

Six drawn textures, 20 seeds each, tiles of 32 x 32, from a 64 px window that does not repeat and from a square tile that does.
First number: % of the laid ground's 4 x 4 patches that the texture has nowhere. Second: % of tiles that the check calls a seam.

| Texture | cut straight out | joins dithered as in `tile` | `hextile` |
|---|---|---|---|
| flat4, window | 2.2 / 15 | 6.5 / 0 | 1.0 / 5 |
| flat4, square tile | 1.2 / 10 | 3.6 / 5 | 0.5 / 5 |
| sparse, window | 1.8 / 55 | 9.9 / 20 | 0.4 / 5 |
| sparse, square tile | 2.3 / 70 | 6.1 / 15 | 0.1 / 5 |
| stones, window | 9.1 / 45 | 30.5 / 5 | 6.1 / 0 |
| stones, square tile | 7.0 / 30 | 18.5 / 0 | 2.8 / 0 |
| grass, window | 16.4 / 10 | 43.2 / 5 | 17.9 / 5 |
| grass, square tile | 12.1 / 20 | 24.7 / 15 | 10.8 / 5 |
| bricks, window | 19.1 / 80 | 48.0 / 0 | 17.4 / 0 |
| bricks, square tile | 13.2 / 90 | 28.1 / 5 | 5.8 / 0 |
| planks, window | 14.9 / 100 | 30.0 / 5 | 9.9 / 0 |
| planks, square tile | 13.9 / 95 | 29.5 / 5 | 7.4 / 5 |

- `hextile` has fewer foreign patches than a straight cut on 11 of 12 rows (grass from a window: 17.9 against 16.4) and fewer than
  dithered joins on all.
- The check calls 52% of the straight cuts, 7% of the dithered and 3% of the made ones. It compares a side with the same outline
  at every row and column of the same ground and wants 10% more than the strongest of them; without those 10% twice as many made
  tiles were called.

## Limits

- The check follows the outline. Twelve pixel boards on a flat topped tile of 32 px cannot meet (the steps are 32 and 16), so they
  break inside the tile and nothing is called. The share of foreign patches does not tell this apart either: 12% there,
  13% on a paving that looks right. The recipe names the spacings that fit.
- Quiet or sparse ground (water with a few waves, leaves) looks the same cut straight.
- A tile family with a shared border exists for square tiles only.
