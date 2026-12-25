# Tile families: what was measured (2026-12-24, 1.43.0)

Material: 34 hand-made 48 px ground tiles from a commercial tileset on this computer (grass, dirt, sand, cobble, brick,
lava, slabs; not in the repository), each also as a 24 px 12-colour and a 16 px 8-colour version. 14 tiles set the limits,
20 were held out.

## Faults of one tile
Planted on the 48 px tiles: border ring 12% darker, light running +-12% across, a round 12 px spot, 5% lone pixels.

| Fault | Found, tuning | Found, held out | Baseline |
|---|---|---|---|
| dark ring | 14 of 14 | 19 of 20 | seam limit: 0 more than on the clean tiles |
| gradient | 14 of 14 | 18 of 20 | seam limit: 12 and 12, and it does not say why |
| bold spot | 13 of 14 | 16 of 20 (misses: busy cobble) | the largest deviation alone also flags clean lava |

Clean tiles blamed: 0 of 14, 3 of 20. Two are paving slabs with a real bevelled border and one is moss with a darker edge, so faults warn and do not fail.
Lone pixels do not separate (clean cobble 0.041, planted grass 0.027): reported only. A faint light ring (under 2) passes.
Dropped: the strength of the first wave across the tile, meant for a gradient that `tile` already hid. It found 2 of 14.

## Variants
Join step over the tile's mean inside step, 14 and 15 held-out tiles that wrap (48 px / 24 px):
plain paste 1.57 / 1.14, ordered-dither fade 1.61 / 1.17, least-difference cut **1.18 / 1.06**. Added lone pixels:
0.23%, 1.60%, 0.07% at 48 px. A wider band joins better and repeats more (48 px held out: T/16 0.35 and 1.35, T/8 0.44 and
1.23, T/5 0.49 and 1.18); T/8 is the default.

## Layout
Likeness to itself one to three tiles over, 12 x 12 cells, band T/5: one tile 1.0, random cells 0.52, no equal neighbours
0.50, whole patches of one variant 0.66, ragged pixel patches with offsets 0.17. The last breaks stones and bricks along
every patch edge (join 1.68, seen in the picture) and needs a baked ground, so the no-equal-neighbours map won.
With the defaults over all 34 tiles: 0.47 (48 px), 0.49 (24 px), 0.51 (16 px).

## Gate for a set
26 wrapping tiles, 48 px, one planted fault each: gate / a 1.5 seam limit alone.
Good variant 0 / 4 refused; inside 8% lighter 26 / 4; the same locked to the base's colours 21 / 4; shifted 3 px 26 / 23;
one border pixel 26 / 5; same as the base 26 / 4. The 24 px versions: 0, 26, 19, 26, 25, 26.
