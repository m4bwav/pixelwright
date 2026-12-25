# Part masks, halo and motion: what was measured (2026-12-24, 1.44.0)

## Masks for `layers` (gap 3)
Ground truth: 16 side-view battlers (64 px) with a weapon composited behind them from a separate sheet, so the weapon's
visible pixels are known. Eight for choosing the route, eight held out. Overlap = intersection over union with the truth.

| Route | First eight | Held out | Time |
|---|---|---|---|
| tight box, as `--part x0,y0,x1,y1` | 0.66 | 0.78 | none |
| the same box drawn up to 3 px too large | 0.61 | 0.74 | none |
| layered image model, 3 layers | weapon never separate (2 of 2) | | 3 min |
| layered image model, 4 layers and a prompt naming the parts | never separate (2 of 2): outline, shading and hair split off | | 3 min |
| SAM 3.1, the weapon's name | 0.61: five good, axe and crossbow take the whole figure, bow the scarf | | 1 s |
| SAM 3.1, one click | 0.51 | | 1 s |
| SAM 3.1, tight box | 0.85 | 0.89 | 1 s |
| **SAM 3.1, rough box** | **0.84** | **0.88** | 1 s |

Both bows fail (0.29, 0.32): most of the bow is behind the hand. Without them the rough box gives 0.92 and 0.96.
By eye: "hair" was right on 8 of 8, "head" on 4, "arm" mostly took the weapon. A grey canvas beats black (0.83, 0.78).
The tool is `sprite_mask.py` in comfyui-gen; `layers` takes its mask unchanged.

## halo (gap 4)
86 sprites (56 battler frames, 30 enemies), edges blended with white, grey, green, magenta or blue: a soft render cut by
alpha, and flat blends of 30, 50 and 70%.
Testing the blend line in OKLab found 67% (battlers) and 81% (enemies) at a limit of 0.25; in sRGB, where renderers
blend, 94 to 100% per kind at 0.2, chosen on the battlers. Clean sprites peak at 0.06 and 0.15 (limit 0.2). The colour is named right in every
soft render, in 74 to 81% of the faint 30% blends (grey for white). Black is out: clean outlines score up to 0.78.
Repair, silhouette against the true one: halo 0.951, one pass 0.967, two 0.955; dropping the whole edge 0.943.
The halos are synthetic; no sprite with a halo from the wild was at hand.

## motion (gap 4)
Tried on two wiki loops: the breathing figure lists the arms and the dress folds, the sparks their sources and three
specks. It has no measure to beat: a contact sheet shows frames, not where they differ. `--still` is the part that gates.
