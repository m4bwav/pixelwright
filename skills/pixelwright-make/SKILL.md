---
name: pixelwright-make
description: "Turn an AI render, PixelLab output or a hand drawing into real pixel art, or tidy pixel art that is almost there. pxw.py snaps the image to its true pixel grid (detects scale, including fractional, and offset; one pixel per block by mode, never by averaging), clears a flat background, locks colours to a palette (PICO-8, a .hex or .gpl file, or every colour of the set's existing sprites) or extracts N colours, ordered dither, palette swaps, binary alpha, stray pixels fixed, doubled outlines thinned, an outline or selective outline added, a tight crop to a power of two or engine size, wrapping tiles, and gates the result (palette, budget, alpha, size, seam, then artwright's aw.py pixel). Use on 'make this real pixel art', 'fix the grid', 'snap this AI sprite', 'reduce to 16 colours', 'use the PICO-8 palette', 'match my other sprites' palette', 'add an outline', 'make this tile seamless', 'crop to 32x32'. Rendering is comfyui-gen; animating a still is pixelwright-animate; judging pixel art is artwright-pixel."
---
<!-- harvestwright: asf-edit-locality https://github.com/0x0funky/agent-sprite-forge/blob/main/skills/generate2dmap/scripts/edit_locality_check.py tier - 2026-12-02 (unpad --before/--edit; MIT, idea only) -->

# pixelwright-make

An image model paints something that looks like pixel art: thousands of colours, a block size that wanders, soft
edges, a background. This skill makes it real: one pixel per block, a locked palette, hard alpha, clean edges, the
size the engine wants. It fixes; artwright-pixel judges. Never copy artwright's checks here.

Script: `../pixelwright/scripts/pxw.py` (Python 3.9+, numpy, Pillow). Every command prints one JSON object and exits
1 when its gates fail (a usage error prints argparse's text and exits 2). Recipe schema and command details: [references/recipe.md](references/recipe.md).

## Step 0: ready

1. Read the plugin's `evergreen.json`; past `next_due` or a `contradiction`: say so in one line, refresh after.
2. `pxw.py doctor` must say `ok: true`; `aw` is artwright's `aw.py`. Without it the `aw_pixel` gate is skipped:
   say so, and look harder at the preview yourself.
3. Know three things before starting (ask only what the request does not say): the **native size** (32x32 icon,
   16 px tiles, a 64 px character), the **palette** (a name, a file, or "match these sprites"), and the **colour
   budget** (default: the palette's size; artwright suggests 12 at 32x32 and 16 at 64x64). The smallest feature
   that must read (an eye, a key's teeth) sets the native size; tiles agree on one size before any are made, since
   a 32 px tile is four times the work of a 16.
4. Know the game's backgrounds (light, dark, busy) when an outline is wanted, and whether the sprite will move.

## Step 1: measure what came in

`aw.py pixel <render.png>` when artwright is installed: a raw render shows a scale, low lattice alignment and
thousands of colours. Then `pxw.py snap <render.png> snapped.png` alone and read `scale`, `native` and
`coherence` or `contrast` (both absent when no grid is found):

- `native` should be close to the size you expected. Scale 1 on a render means no grid (no `pitch_source`,
  coherence under 0.5): it is painted. Do not snap; downscale it in the pipeline that made it
  (comfyui-gen's `make_sprite.py`), then palette and clean only.
- A wrong `native` (half or double): pass `--scale` (render width / native width) and check again.
- `pitch_source: "refit"`: a whole picture enlarged smoothly, size sure. `"spectrum"`: blurred, compressed or cropped
  (`contrast` near 0 is sure, 0.7 a guess). A known layout beats a guess: `--scale 4 --offset 0,0` for boogu sheets.
- `one_px`, `fine_steps` (detail or steps of one pixel) or `one_copy` (a sheet's layout): at its own size, unchanged; else `--scale`.
- `uniform_blocks` far under 1 on a clean upscale means the offset is wrong; give `--offset`.
- `grid: "bent"`: grid lines that wave or drift, pulled straight; the size may be off by one cell. `"elastic"`: cell
  edges walked to strong boundaries (jitter). `--elastic off` (recipe `snap.elastic`) keeps an even grid, `on` walks.

## Step 2: write the recipe and make

One JSON per sprite (or `{"sprites": [...]}` for a set); every step is optional; order: snap, background, palette, clean, crop, tile.

```json
{"id": "potion", "input": "render.png", "palette": "from:../sprites/chest.png,../sprites/key.png",
 "clean": {"orphans": true, "thin": true, "outline": "selective", "light": "top-left"},
 "crop": {"pad": 1, "size": "32x32", "anchor": "bottom"}, "budget": 16}
```

```
pxw.py make recipe.json out --root <folder the recipe's paths are relative to>
```

It writes `out/<id>.png` (the sprite), `<id>.x4.png` (nearest-neighbour preview), `<id>.gpl` (the colours it
uses, for Aseprite or GIMP) and `<id>.make.json` (every step's numbers and the gates).

Choosing:

- **Palette**: `from:` the set's sprites for an existing set; a named one (`pico-8`, a file) for a fresh style;
  `{"colours": N, "reduce": "cluster"}` otherwise: nearer to the source than median cut (default), no new colours.
- **Dither**: off, unless the human asks or a large gradient bands, and off for any sprite that will be animated
  (the pattern crawls); `{"pattern": "bayer4", "space": "linear", "max_step": 0.12}` keeps the light and mixes only
  neighbouring steps (ordered only; error diffusion reads as noise).
- **Outline**: `selective` (a darker shade of each edge pixel's own colour, lighter on the lit side) suits dark or
  neutral backgrounds; on light or busy ones it breaks up, so use `auto` (the darkest palette colour all round); a
  colour forces one; `selective` with `"light": "none"` gives a coloured outline. A render that already has an
  outline: `thin` first, and no new outline. `"corners": true` (pixel-perfect) or `"square_lines": true` (4-connected).
- **Background with holes**: a ring, a handle or a gap between arm and body keeps the background colour inside;
  `{"background": {"holes": 4}}` clears those too (a window meant to show sky: leave it off).
- **Render on a key colour** (green or magenta screen): `{"background": {"key": "green"}}` or `pxw.py bg in out
  --key magenta` keys by the key channel's excess, clamping spill (binary; `--ramp 35,90` soft). `--key measured`
  keys an off-key painted background, no tinted rim; `--key auto` exits 1 naming a better key. A cut-out from elsewhere: `pxw.py halo in.png --view v.png [--fix out.png]` finds the old white, grey or key colour left in its edge.
- **Far layers**: `"fog": {"colour": <the sky>, "amount": 0.4}` (middle) or 0.8 (far), with the palette step on.
- **Orphans**: on for renders (they are noise). Off for hand-made art, where a lone pixel may be an eye or a glint.
- **Tiles**: `"tile": true` (or `{"band": N}`) wraps a ground tile; the gate checks the seam. One tile still shows its grid: `tilecheck`, `tilevary`, `tilelay` ([recipe](references/recipe.md#tile-families)). Hexagons: `hextile` ([recipe](references/recipe.md#hexagon-tiles)). **Many small items**: render them on one sheet, then `pxw.py items sheet.png out --sheet 4x4` ([recipe](references/recipe.md#item-sheets)); never cut first and `make` each cell.

## Step 3: gates

`make.json` `gates` must all hold, and the command exits 0:

| Gate | Rule |
|---|---|
| `alpha_binary` | every alpha is 0 or 255 |
| `colours_outside_palette` | 0 (an explicit outline colour counts as allowed) |
| `within_budget` | unique colours at or under `budget` |
| `size_ok` | the canvas is the size asked for |
| `seam_ok` | tiles: the step across the wrap edge is at most 1.5x the mean step inside |
| `aw_pixel.clean_pixel_art` | artwright's verdict (integer scale, alignment, uniform blocks, no blend pixels, budget, alpha); `problems` says why not |

A repaint of a 3D guide render (a prop painted over its clay) also runs `pxw.py overlap <guide> <repaint>...`:
raw silhouette IoU, warn under 0.85, fail under 0.70; `iou_fit` says whether it only moved or scaled
([references/recipe.md](references/recipe.md)). Its colours go through the palette step with `from:` the set's
sprites, which is the colour match (img2img pales them toward the clay). A prop for a 2D scene then gets
`pxw.py shadow <sprite> <outdir>`: a drop-shadow sprite and a feet anchor JSON (Phaser, Godot, Unity).

`pxw.py tells <sprite.png> [--tile 8]` (native scale) reports three generated-art tells artwright does not see:
`speckle_share` (1-2 px same-colour islands), `detail_cv` (low = equal detail everywhere), `mirror_lr` (1.0 = exact
mirror), plus `tells` and the first speck coordinates. Report it, never gate on it: one tell proves nothing, and the
held-out pair came out reversed (CHANGELOG 0.34.1).

A gate that fails twice on the same sprite stops the work: report the gate JSON, do not loosen the budget to pass.

## Step 4: look

Read `<id>.x4.png` before a human sees it, then critique with artwright-pixel (silhouette, value, palette roles,
clusters, outlines, light, in that order). Typical repairs: a detail lost in the snap (an eye, a highlight) means
the render's detail is finer than the grid: render with bigger shapes or choose a larger native size; a muddy
palette means too few colours for the value range: first share ramp ends between materials (one highlight for two
greens, skin and wood meeting in one shadow), then raise the budget by 2 to 4 rather than dithering. A new
material ramp: `pxw.py ramp --base HEX` (lightens by hue, not white); a palette whose lights look chalky:
`pxw.py ramp --check ramp.hex`; a hue the palette cannot hold: `steps.palette.shift` ([recipe](references/recipe.md)).
One fix at a time, then `make` again.

Craft rules (after claude-pxl, MIT): no outline at 16 px and under; shine is a lighter tone, white only for metal
or gem glints; pure black only as outline, never in shadow; 2 to 4 shades per material; a sprite the game flips is
lit from straight above; every surface mark has a cause. Replacing approved art: show old and new side by side. Drawing or repairing an item (stone, gold, wood, glass, water...): shading order and 14 materials in [materials](references/materials.md).

## Hand-offs

- Animating the finished still: pixelwright-animate (its `still` is `out/<id>.png`).
- Recolour variants (enemy tiers, team colours, night tiles): `pxw.py swap out/<id>.png v.png --map map.json`.
  A mirrored copy also mirrors the light: re-light it, or accept it knowingly.
- Editing by hand: the user's Aseprite (`aseprite --batch in.png --palette out/<id>.gpl --color-mode indexed
  --save-as x.aseprite`) or an Aseprite MCP server. After the human's edit, `pxw.py touchup out/<id>.png edited.png` says what changed; ask why and write the rule down ([recipe](references/recipe.md#learning-from-the-humans-edit)).
- Normal maps, only when the game moves lights over sprites (2.5D, torches, day cycles): `pxw.py normals
  out/<id>.png out --relit` (sheets: `--frame-size WxH`; GIFs: frames side by side) writes `<id>_n.png`; check the
  relit strip. Unity URP 2D: Sprite Editor Secondary Textures, name `_NormalMap`. Godot 4: a CanvasTexture's
  normal texture. Both use green up; `--green-down` only for DirectX-style engines. Dark paint reads as low. Glow and shine: `--materials` ([recipe](references/recipe.md#what-glows-and-what-shines)).
- Rotating a sprite or a part: `pxw.py rotate in.png out.png --deg 30` (RotSprite, no new colours). Tilemaps:
  `pxw.py tileset map.png out --cell 8 --flip` (tiles.png + tilemap.json). Ramp recolour and shading,
  `--dither fs` or `atkinson` (quieter lights and darks; stills only), thick outlines: [recipe](references/recipe.md#commands).
- A 3D model to sprites in 4, 8 or 16 facings: `pxw.py rendersheet` ([from-3d](references/from-3d.md)); it beats every route below when a model exists. No model, pseudo-3D (cars, crates, trees from above): `pxw.py stack slices.png sheet.png --angles 16
  [--method rotsprite] [--squash 0.75] [--outline 1a1a22] [--gif t.gif]` draws the slices (a vertical strip,
  bottom first, or a folder) turned, 1 px up per layer; `--squash 0.75` angles the camera, `--outline` rings the
  finished stack once. Slices: the user's, a voxel export, or `pxw.py carve views.png slices.png [--round]` from
  four same-scale orthographic views in a row (TOP front down, SIDE front left, FRONT, BACK), a visual hull;
  `--round` for towers and pots narrower than their base; hidden hollows fill in; draw posts 2 px wide.
- Retro console limits (Game Boy, NES): `pxw.py fit out/<id>.png --target gb|nes [--flip]` counts unique 8x8
  tiles and colours per tile or attribute area and fails when over; lock to `--palette gameboy` first.
- Editing an existing sprite with an image-edit model (Klein, Qwen-Edit): `pxw.py pad in.png p.png` puts it on
  a black 1024 canvas at the largest integer scale and writes the box to `p.json`; prompt "keep the black border
  and canvas size, change only the sprite"; then `pxw.py unpad edited.png out.png --box p.json` and `palette`.
  Measured gain over a plain stretch is small (colour match 0.90 vs 0.87); the win is the exact box. Back views
  fail more often. Add `--before p.png --edit U0,V0,U1,V1` (shares of the canvas) to refuse an edit that touched
  the border or anything outside the edit box (a shift, a darkened face, relighting); `pxw.py locality before after
  --edit ... --diff d.png` runs the same gate alone (6/6 synthetic edits judged right; unpad alone accepted all).
- A new cast member in the master's pixel size: `pxw.py pad master.png p.png --beside --border c8c8c8` puts the
  master on the left half (feet on a ground line) and the box on the empty right half, on the master's grid; prompt
  the edit model with the `prompt` it prints plus the new character, then `pxw.py unpad edited.png new.png --box
  p.json`. Drawn alone with the master only as a reference, Klein's mage came out at block 4-6 for a master at 8
  (3 seeds); beside it, 7-8. Skip `--before` here: the model redraws the master a little (21% changed).
- Eight facings from one render: prompt a 3x3 ring, centre empty, top row back views, middle row profiles facing
  outward, bottom row front views, each figure clear of its cell edge. Klein 4B passed the gate on ~1 render in 5
  with the right rows; run 5-6 seeds. `pxw.py dirs sheet.png frames/` writes N..NW and fails on a filled centre,
  two subjects in a cell or an edge touch. Figures that face the centre: `--names SE,S,SW,E,W,NE,N,NW`. It does not test facing: look, then `snap`.
- Four facings, cheaper: Klein 4B + fal's spritesheet LoRA (Apache-2.0, strength 1.1, "2x2 sprite sheet", one
  reference image, red background) drew a clean 2x2 grid 5/6 vs 3/6 without it, 8.6 s vs 12 s. It sets the layout,
  not four distinct views (3/6; it repeats the back view). `pxw.py dirs sheet.png frames/ --grid 2x2` writes
  S, E, N, W (`--names` to rename) and lists `repeated` silhouettes: a side pair is expected, a front/back pair
  means a re-roll. Then `bg`, `snap`.
- Walk/attack/hurt sheet, 6x4 cells of 32x48: comfyui-gen's `boogu-walk-sheet` (768x768, civitai 3046939 LoRA,
  credit its author; plain-backdrop reference only, scenery leaks into a ground strip). Its 4x grid is soft:
  auto snap missed it on 4/4 sheets, so force `pxw.py snap sheet.png s.png --scale 4 --offset 0,0` (192x192),
  then `bg`, `palette`, and `pxw.py dirs s.png frames/ --grid 6x4` (24 frames, walk baselines per row).
- Many finished sprites of mixed sizes for one engine: `pxw.py atlas out.png a.png b.png ... --max 2048 --pad 2
  --extrude 1` shelf-packs them into pages with TexturePacker hash JSON (Phaser `load.atlas`, PixiJS). Keep
  `--extrude 1`: without it filtering sampled 966 off-colour edge pixels on a 26-sprite test set, with it 0.
- Editable hand-off: `pxw.py aseprite out.aseprite f0.png f1.png ... --duration 100 --tag walk:0-3` (or one strip
  with `--sheet W`) gives the artist frames, timings and tags in Aseprite; `--layer NAME=files` adds layers on top. Parts to move by hand or rig: `pxw.py layers out/<id>.png parts --part arm=arm.png` (front part first; a mask or `x0,y0,x1,y1`; comfyui-gen's `sprite_mask.py` cuts a mask from a rough box) fills 3 px of what each part hides, so a small move opens no hole. Square floor texture to an isometric
  tile: `pxw.py iso tex.png tile.png --scale 2`; blocks, items at 16/24/32, isometric draw order (`isoorder`): [blocks](references/blocks.md).
- Hi-res art to pixels: ask the image model for clean flat lineless art (at most 3 tones per material, no
  outlines, plain backdrop), never for "pixel art", then `pxw.py pixelize master.png s.png --height 80
  --colours 16` (palette from the source, majority vote per cell, binary alpha, `--outline auto` takes a dark
  of the dominant hue). On a 1024 px flat knight at 80 px: lone pixels 8.8% with blend-then-palette, 0.9% here.
- UI: one panel, `nineslice p.png` (margins, strips that smear); a sheet, `uikit s.png kit.json out` ([recipe](references/recipe.md#ui-kits)).
- Engine import (point filter, no compression, integer pixels per unit): the engine plugin, named, not configured.
- Other fixers: Pixel Snapper, unfake, proper-pixel-art (artwright-pixel's references). Use one when the human
  already has it; compare with `aw.py pixel` and keep whichever scores cleaner.

## Guards

- Never overwrite the user's art; outputs go to a new folder.
- Never smooth-resize pixel art; every scale in this skill is nearest-neighbour.
- Never answer "is this AI-made" from the pixels.

## Lettering

A font, score digits or menu text on a pixel grid: read [references/pixel-type.md](references/pixel-type.md) before drawing; `pxw.py font` turns an atlas into a TTF. Art bound for non-square cells (knitting, cross-stitch, odd panels): its Non-square output cells section. The snap and palette steps above still apply to each sheet.

## Seasonal overlays

Snow, frost or moss layered on finished building sprites: read [references/seasonal-overlays.md](references/seasonal-overlays.md) first. Roof finding is the cost; budget a look per sprite.

## Maintenance

Evergreen unit at the plugin root: `evergreen.json`, [RESEARCH.md](../../RESEARCH.md),
[CHANGELOG.md](../../CHANGELOG.md), [LEARNINGS.md](../../LEARNINGS.md), [TESTS.md](../../TESTS.md),
[MAINTENANCE.md](../../MAINTENANCE.md). Write a learning when corrected, when the same error happens twice, or when
a workaround is found.
