---
name: pixelwright
description: "Start here for pixel art and 2D sprite work an agent should make or animate, when no sibling clearly owns the request: picks the route, checks pxw.py is ready, and hands over. pixelwright-make turns an AI render, PixelLab output or a drawing into real pixel art (grid snap, palette lock, outline, crop, tiles, gates); pixelwright-animate animates an existing still in code inside region masks (glows, sparks, parts, construction, sheets, a review page). A new sprite from scratch is rendered with comfyui-gen (or PixelLab) first, then made real here. Use on 'make me a pixel art sprite of', 'pixel art for my game', 'turn this into pixel art and animate it', 'turn my 3D model into sprites', 'sprite pipeline', 'pixelwright', 'spritewright' (the old name). Measuring and critiquing pixel art is artwright-pixel; engine import is the engine plugin. Also 'refresh pixelwright', 'is pixelwright stale'."
---

# pixelwright

Pixel art an agent can trust: code makes the pixels, gates prove them, a human picks. Two jobs, one script.

Script: `scripts/pxw.py` (Python 3.9+, numpy and Pillow only; Windows, macOS, Linux). Every command prints one
JSON object; exit 1 means a check failed, 2 a usage error (argparse's usage text, not JSON). `pxw.py doctor` first: it must say `ok: true`
(missing packages: `python -m pip install numpy pillow`). `aw` in its output is artwright's `aw.py`, the judge.

## Route

| The request | Go to |
|---|---|
| A new sprite, icon, tile or item from a description | render it (comfyui-gen, or PixelLab when the human pays for it), then pixelwright-make |
| A small new icon, tile or UI piece with a settled palette (untested here) | draw it as a palette-keyed grid of strings in code (or claude-pxl, MIT, when installed), then pixelwright-make without snap; costs about 20-34k output tokens and 3.5-6 min per sprite at xhigh, not pro-grade ([1xso9c4](https://www.reddit.com/r/aigamedev/comments/1xso9c4/)) |
| Many small sprites from a seed without art: creatures with an idle loop, potions, swords, shields, or children of two finished sprites | procwright, when installed: `critter.py`, `breed.py A.png B.png` (`--out`: own size, transparent), `icon.py`, `sprite.py` (`--png F --scale 1`: own size on one flat ground; cut it with `bg F OUT --holes 1 --tol 1`). They are on their true grid: skip `snap` |
| A render or drawing that should become clean pixel art, a palette, an outline, a tile, a size | [pixelwright-make](../pixelwright-make/SKILL.md) |
| A 4-direction walk/attack/hurt sheet (6x4 cells of 32x48) from one character reference | comfyui-gen `boogu-walk-sheet`, then `pxw.py snap --scale 4 --offset 0,0` (auto snap misses this soft 4x grid), `bg`, `palette`, `dirs --grid 6x4`; [pixelwright-make](../pixelwright-make/SKILL.md#hand-offs) |
| An existing still that should move (use, placement, idle loop), a sprite sheet, a review page | [pixelwright-animate](../pixelwright-animate/SKILL.md) |
| Normal maps so 2D lights shade a sprite, sheet or GIF | [pixelwright-make](../pixelwright-make/SKILL.md#hand-offs) (`pxw.py normals`) |
| Edit an existing sprite with an image model, or cut an 8-direction ring sheet | [pixelwright-make](../pixelwright-make/SKILL.md#hand-offs) (`pxw.py pad`/`unpad`, `pxw.py dirs`) |
| A model's animated GIF or video frames (explosion, lightning, spell) to clean into a sheet | [pixelwright-animate](../pixelwright-animate/references/model-effects.md) (`pxw.py anim`) |
| A 3D model (GLB, .blend, FBX) as pixel art, a unit in 4, 8 or 16 facings, a sheet that turns | polywright's `pw.py directions` renders it, `pxw.py rendersheet` makes the sheet: [from-3d](../pixelwright-make/references/from-3d.md) |
| Both: "make this a sprite and animate it" | make first; its `out/<id>.png` is the animation's `still` |
| "Is this good pixel art", "what is wrong with this sprite" | artwright-pixel (measures and critiques; never fixes) |
| Importing into Unity, Godot or Roblox | the engine plugin; pixelwright names the rules, it does not configure the engine |

Painted sprites (soft edges, brush texture, thousands of colours on purpose) are not pixel art: do not snap or
quantise them. pixelwright-animate handles painted stills; artwright's `aw.py sprite` judges them.

## Will it read on the floor?

Cutting a sprite off a rendered background: prefer art made on transparency, then a key colour the subject does not use (`bg --key auto`). A grey or light background cut by colour bites see-through holes in faces. Gate every cut with `pxw.py holes <cut> --source <uncut> --fill <final>`, check generated figures for extra limbs by eye on one sheet, gate rigged frames with `pxw.py intact <still> <frames>` and each hand or prop with `pxw.py rigid <still> <frames> --box x0,y0,x1,y1` (a limb cut through the part makes it pulse), each swung limb with `pxw.py limbcut <still> <mask> --hand <box>` (clothing cut with the arm), clean each still's feet and leg gaps with `pxw.py debris <cut> --bg-from <uncut> --fix` before rigging (backdrop between the legs, floor haze and specks, pinholes; again on built frames), and clean every built frame with `pxw.py islands <frames> --fix` (loose specks, crumbs); routes, flags and fixes are in [references/transparent-assets.md](references/transparent-assets.md).

Before shipping a sheet into a dark or tinted scene, run `pxw.py legible <sheet> --bg floor.png --tint R,G,B
[--brief keep.json]`. It reports per frame the tinted CIE L* median and p90, contrast against the floor's median,
opaque area and colours; a brief's `regions` (frame-relative `rects`, palette `colours`, or both) are counted
against `keep: {region: min_px}` so a sword or face that shrinks away in one frame is named. Misses are warnings
(exit 0): fix the art or the light, not the threshold.

## Craft checks (SLYNYRD harvest)

Colour: `ramp --check` (shape flags) and `ramp --wheel N --desat D` (palette grid); NES look: `fit --target nes
--sprite|--scene`. Iso: `isolines`, `isocircle`. Scenes: `parallax`, `screen`. Motion: `strike`, `flash`. Rules
behind them: make's [recipe.md](../pixelwright-make/references/recipe.md) and animate's
[timing-and-gates.md](../pixelwright-animate/references/timing-and-gates.md).

## Craft checks (saint11 harvest)

Motion: `squash` (each frame's opaque area against the rest frame; one-axis squash flagged). Effects: `shine`
(slanted band sweep, palette plus one colour), `glitch` (seeded strip, V-sync, scanline, noise and blank frames,
no new colours), `reflect` (water reflection below a sprite or scene: mirror, checker or Bayer dither mask, seeded single-row shifts and pixel drops, no new colours; hand-draw ripples after), `snow` (1 px flakes shown only inside lamp light cones, lifted by the light; `--light x,y,spread,reach,width`), `neonrain` (rain in every colour of the scene's lights falling into a pool that is a broken mirror of those lights: horizontal dashes in the scene's palette, thinning with depth, splashes where drops land, a hue-stepping light orb; `--bg` scene, `--floor`), `rain` (transparent loop of held, phase-offset streaks in faint shades with a rogue drop; `--bg`
gates contrast). Cycles: `cycle-mirror` (half a run or walk to the whole, `--keep` parts unmirrored), `loopplan` (combined period of part
loops, longer nearby lengths, start offsets for copies), `gait --quad LH LF RH RF` (four leg layers: walk footfall order). Rules
behind them:
animate's [effects.md](../pixelwright-animate/references/effects.md).
Colour: `ramp --check pal --material metal|ice|slime` (material rules: metal lights cool and grey, darks warm; ice six cool steps to snow; slime four tones with a hard highlight).
Lines: `lines` (step rhythm at any angle: regular, repeating pattern, curve or broken; `--color` flags 2x2 thick spots); `aa` (halftone values, no anti-alias on 1:1 steps, concentric bands); `tells --colour` (hue families, loud share); `clusters` (clusters per colour, orphans, small clusters, weak corner links).

Half-vector renders: an image model asked for pixel art often paints some parts as smooth vector art (round helmets, anti-aliased eyes). Run `offgrid RENDER --heatmap H.png` on every pixel-art render before snapping: it flags off-axis edges above 0.30 and marks the smooth regions. When it flags, use `--fix OUT` (rebuilds the picture through `pixelize`) or re-render with bigger pixels and fewer details, then check again.

Wrong pixel density, or pixel art in only part of the picture: `blocks RENDER [--expect 32x48] [--heatmap H.png] [--fix OUT]` finds the block size from run lengths (the stretches between colour steps are whole multiples of it; when that is only a guess it tries every size 2-32 and keeps the one that holds in the most tiles), then judges each 8x8-block tile: edges on the block lines, blocks of one colour, no gradient inside blocks. Verdict `pixel` (5 % of tiles or fewer fail), `mixed` or `not-pixel`; `--expect` fails when the blocks give another native size. Correcting: `size_mismatch` or `mixed` with small failing patches: `--fix` snaps the whole picture to the found grid (elastic edges for a weak grid), then `fit` or `palette`; big painted areas: `offgrid --fix` (pixelize) or re-render; no size holds anywhere (`not-pixel`, every size over 0.5): re-render, snapping cannot rescue it. On Boogu walk sheets it finds the 4 px grid auto `snap` misses: pass that scale on.
Isometric: `isoorder` (draw order of box-built sprites or whole items at each quarter turn, and what no order can draw right). Top-down: `ysort` (sort offset where a prop meets the ground; `--split` cuts tall or L-shaped props into pieces, `--span` caps a slope's drift, `--overhang` joins arms and canopies to their post, `--float` for hovering ones).

## Studying found pixel art

Learning from art in a folder (wallpapers, downloads, a harvest): `pxw.py find DIR --study STUDY [--move-to DIR/pixel-art --apply]` scores every still, animated GIF/WebP and video (mp4/webm/mov, 4 frames through ffmpeg; codec blur lowers their scores, so all videos are listed under `videos` to look at by eye) (grid on whole or fractional scales, block purity against screentone, hardness against JPEG tiles; 0.75 threshold), and `--study` snaps each hit back to native pixels (up to 4 frames) with `study.json` (scale, colours, top palette). Then `pxw.py tech STUDY --md techniques.md` measures palette size, ramps and hue shift, outline style (dark or selout), dither, AA, cluster size and contrast, and names the best example of each so a harvest opens those first. photowright's `pixelart` is the same detector for sorting without study copies.

## Tutorial cards

`pxw.py tutorial card.json out --name X` renders an animated tutorial card (title band, labelled panels that
loop their own art, highlighted notes, do/don't tags) to a GIF and a still for a README or wiki page, with fit
and palette gates. Spec and craft: [tutorial-cards.md](../pixelwright-animate/references/tutorial-cards.md).

## Sfxwright, when installed

Pixelwright makes no sound. If the sfxwright plugin is present, hand it the actions that need one; `synth retro` suits a pixel game and needs no model. Read its `sounds.json` for the picked files to pair with each strip. Without it, every step here still works.

## Shared rules

- The human's art is never overwritten. Outputs go to a new folder; a shipped still is replaced only on their say-so.
- Everything is nearest-neighbour. Never smooth-resize pixel art, never judge it from a smoothed preview.
- A gate that fails twice for the same sprite stops the work: report the JSON, never loosen a threshold to pass.
- A sprite set shares one palette and one pixel density; take the palette from the set (`from:`) when one exists.
- Paid generators (PixelLab) need the human's yes first, naming what and what it costs; keys come from the
  environment (`PIXELLAB_API_KEY`), never a file.

## Upgrading from spritewright

spritewright was this plugin's name until 0.6.0. `sw.py` still runs (a shim in pixelwright-animate) for one release;
`SPRITEWRIGHT_AW` is still read beside `PIXELWRIGHT_AW`. Briefs, sheets and gates files are unchanged.

## Maintenance

Evergreen unit at the plugin root: `evergreen.json`, [RESEARCH.md](../../RESEARCH.md),
[CHANGELOG.md](../../CHANGELOG.md), [LEARNINGS.md](../../LEARNINGS.md), [TESTS.md](../../TESTS.md),
[MAINTENANCE.md](../../MAINTENANCE.md). On 'refresh pixelwright': follow MAINTENANCE.md.
