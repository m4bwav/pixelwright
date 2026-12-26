# Make recipe and commands

<!-- Provenance: harvested from https://www.slynyrd.com/pixelblog-catalogue (items slynyrd-color-light, slynyrd-projection, slynyrd-scene-studies, slynyrd-tiles-env, slynyrd-animation, slynyrd-sprites-scale), methods written fresh -->
<!-- harvestwright: grimoire-antialias, grimoire-color, grimoire-lines, grimoire-shading, grimoire-export https://medium.com/ (full URL in the harvest notes) blog - 2026-12-05 (the pixel-grimoire rules below; written fresh) -->

Back to [SKILL.md](../SKILL.md).

## Recipe

A JSON object per sprite, a list of them, or `{"sprites": [...]}`. Paths are relative to `--root` (default: the
current folder). Steps run in this order and each is optional.

| Key | Default | Meaning |
|---|---|---|
| `id` | the input's file name | output names `<id>.png`, `.x4.png`, `.gpl`, `.make.json` |
| `input` | required | the render, PixelLab frame or drawing |
| `snap` | `{"scale": "auto"}` | `{"scale": 5.35, "offset": [3, 3]}` to force; `false` skips (native art); `"elastic"` is auto, on or off (walks drifting cell edges; auto when coherence < 0.7); `"detector": "coherence"` uses the first detector alone (1.45 and older), for a sprite that must stay as it was |
| `background` | `"auto"` | the most common border colour (or both greys of a painted transparency checkerboard), flood-filled from the border within `tol` 40 (OKLab x 255); `"R,G,B"`, `{"colour": ..., "tol": N, "holes": N, "fringe": F}`, `{"key": K, "ramp": [35, 90]}` (chroma key on green, magenta, blue or "R,G,B"; see bg below), or `"none"`. `holes` also clears enclosed patches of the background of N+ pixels (inside a ring or a handle, between an arm and the body; off by default, since a window that shows the sky may be meant). `fringe` F (try 2) peels up to two rings of edge pixels within F x tol of the background, the blend halo a soft render leaves; `fringe_left` is reported either way and a hint names `--fringe` when it is over 0. Skipped when the border is already transparent |
| `fog` | none | `{"colour": "R,G,B", "amount": 0.4}`: blend toward the air colour before the palette step, which locks the result again; a far-layer or background variant. Start around 0.4 and inspect the result at native size. A high amount such as 0.8 with a sparse palette such as PICO-8 can collapse every opaque pixel to one colour; the gates still pass because the budget is only a maximum. Lower the amount or choose a palette with more steps near the air colour |
| `palette` | none | `"pico-8"`, a `.hex`/`.txt`/`.gpl` file, `"from:a.png,b.png"`, an integer N, or `{"name": ...}` / `{"colours": N, "reduce": "merge", "merge_threshold": 0.03}` (`reduce`: `median`, the default, `merge` or `cluster`); `"hue_gate": true` in the dict adds the gate `hue_kept` |
| `dither` | none | `"bayer2"`, `"bayer4"` or `"bayer8"`, applied while quantising; or `{"pattern": "bayer4", "space": "linear", "max_step": 0.12}`: `linear` mixes each pixel's two nearest colours in the share that keeps its light (the default `srgb` nudge brightens: mid grey comes out 75% white on black and white instead of about 22%), `max_step` leaves pixels undithered where the pair differ by more than that OKLab lightness, so dither only joins neighbouring ramp steps |
| `clean` | `{"alpha": 128, "orphans": true}` | an object you write replaces the default, so list `"orphans": true` to keep that step; `alpha` threshold (always applied unless `clean` is `false`), `orphans`, `thin`, `outline` (`auto`, `selective`, `"R,G,B"`), `light` (`top-left`, `top-right`, `top`, `none`), `corners` (`true` for the darkest colour, or `"R,G,B"`: pixel-perfect lines, after the outline) |
| `crop` | none | `{"pad": 1, "size": "pow2" or "WxH", "anchor": "bottom" or "centre", "floor": 16}` (`floor`: alpha below it is empty, default 0) |
| `tile` | none | `true` or `{"band": N}` (default band: a quarter of the shorter side) |
| `budget` | the palette's size | unique colour cap for the gate |

## Commands

Each step is also a command, for a quick try or a step the recipe does not cover:

```
pxw.py snap <in> <out> [--scale S] [--offset X,Y] [--max 64] [--elastic auto|on|off] [--detector auto|coherence]
pxw.py bg <in> <out> [--colour auto|R,G,B] [--tol 40] [--holes N]
pxw.py bg <in> <out> --key green|magenta|blue|R,G,B [--ramp 35,90]
pxw.py palette <in> <out> (--palette P | --colours N [--reduce median|merge|cluster] [--merge-threshold 0.03]) [--dither bayer4|fs|atkinson] [--dither-strength 0.5] [--dither-space linear] [--max-step 0.12] [--gpl pal.gpl] [--sort luma|hue|sat|val] [--hue-gate]
pxw.py clean <in> <out> [--alpha 128] [--orphans] [--thin] [--corners] [--outline auto|selective|R,G,B] [--light top-left] [--outline-width N] [--outline-shape diamond|square|circle] [--inside]
pxw.py swap <in.png|frames/> <out.png|out/> (--map map.json | --from a.gpl --to b.gpl | --ramp ramp.hex | --step +1|-1 [--mask m.png] [--palette P | --by touch|colour])
pxw.py ramp (--base HEX [--steps 5] [--shift 25] [--top 0.85] [--gpl g.gpl] [--wheel 8 [--desat 0.25] [--png grid.png]] | --check ramp.hex [--ratio 0.8])
pxw.py isolines <img> [--ratio 2] [--min-len 6] [--color HEX] [--tile 32x16] [--json r.json]
pxw.py isocircle <out> [--w 16] [--plane top|left|right] [--fill HEX]
pxw.py touchup <agent.png> <human.png> [--shift 2] [--top 8] [--diff d.png] [--zoom 8]
pxw.py fit <img> --target nes [--sprite | --scene] [--shared 000000]
pxw.py parallax <far.png> ... <near.png> <outdir> --width W [--speeds 0,1,2] [--overlay sheet.png:N] [--delay 80] [--scale 4] | --width W --plan
pxw.py screen [--native WxH] [--display WxH]... [--tile 16] [--sprite s.png]
pxw.py rotate <in> <out> --deg D [--pivot X,Y] [--method rotsprite|nearest]
pxw.py stack <slices.png|dir> <out> [--angles 16] [--shift 0,-1] [--method nearest|rotsprite] [--count N] [--gif G] [--ms 80]
pxw.py carve <views.png> <slices.png> [--round] [--strip-outline [JUMP]] [--bevel N]
#   --strip-outline: views with a drawn dark outline (else the model grows a dark shell); --bevel 1: chamfer boxy
#   corners (not round shapes). Showcase video: 36-56 slices at 4-6x integer scale; 7-9x wobbles.
pxw.py tileset <in> <outdir> [--cell 8] [--flip] [--columns 16]
pxw.py crop <in> <out> [--pad N] [--size pow2|WxH] [--anchor bottom|centre] [--floor 16]
pxw.py tile <in> <out> [--band N]
pxw.py tilecheck <base.png> [variants...] [--feature F.png...] [--ring N] [--max-drift 2] [--strict]
pxw.py tilevary <base.png> <outdir> [--count 4] [--ring N] [--band N] [--seed 0] [--from edited.png... [--keep-colours]] [--mask]
pxw.py hextile <texture.png> <out.png> [--size 32x32] [--flat] [--band N] [--map m.png] | hextile <tile.png> --check [--flat] [--map m.png]
pxw.py tilelay <outdir> <base.png> <variants...> [--feature F.png...] [--feature-share 0.05] [--map 16x12] [--zoom 1]
pxw.py uikit <sheet.png> <template.json> <outdir> [--reach 3] [--view v.png] | <sheet.png> --propose t.json [--gap 2]
pxw.py palettes
pxw.py halo <sprite.png> [--colour R,G,B] [--view v.png] [--fix out.png]
pxw.py motion <strip.png|x.gif|folder> [heat.png] [--frame-width W] [--still X0,Y0,X1,Y1]... [--stray 3] [--once]
pxw.py overlap <guide.png> <repaint.png>... [--warn 0.85] [--fail 0.70] [--tol 60]
pxw.py shadow <sprite.png> <outdir> [--guide g.png] [--style soft|pixel] [--shape ellipse|cast] [--opacity 0.45]
```

Harvest pa20 (2026-11-19; ideas from Pixelorama and Aseprite's MIT sources, written fresh). Palette files also
read JASC `.pal` (Lospec, Pixelorama). `--dither atkinson` (after sedthh/pyxelate, MIT) passes on 6/8 of the error: a third of FS's speckle on gradients and
cleaner lights and darks, at about twice FS's tone error. `--dither fs` is Floyd-Steinberg (serpentine, clear pixels take no error,
`--dither-strength` scales it): it tracks tone better than Bayer but its pattern is irregular and changes from
frame to frame, so stills and backgrounds only, never animated frames. `--sort` orders the `.gpl` and the reported
palette (default luma, dark to light). `swap --ramp` maps each colour by lightness rank onto a dark-to-light ramp
(gradient map); `swap --step +1|-1 --mask` moves the masked pixels one step along their palette ramp, so shading stays on-palette.
Since 1.53.0 the ramps come from which colours touch in the sprite (all frames of a folder together), so gold does not
step into skin; the end of a ramp stays, `steps` lists every move, and about one in twenty is wrong, so look. With
`--palette`, or `--by colour`, the nearest lighter or darker hue and chroma is taken, as before. `rotate` defaults to RotSprite (Scale2x three
times, rotate at 8x, sample): no new colours and fewer orphan pixels than nearest (2 against 6 on a 30 degree
diagonal). `tileset` keeps each distinct cell once (`--flip` reuses flipped copies) and writes `tiles.png` and
`tilemap.json` (`map`: per cell row-major `[tile, flipX, flipY]`). `clean --outline-width N` grows an outline band
outside the sprite (the canvas clips it: pad first) in the kernel `--outline-shape`; `--inside` puts it on the
sprite's own edge pixels (selective needs `--inside`). Without them the 1 px edge outline is unchanged.

`ramp --base` builds a dark-to-light ramp that lightens by hue, not by white: lights lean toward yellow and darks
toward blue-violet (up to `--shift` degrees in OKLab), chroma peaks on the mid-light step and the top keeps 0.9 of
it (Pickard et al., *Color & Light*, pp. 46-48, 101-102). Strong reds and blues lose chroma at a high top: lower
`--top`. `ramp --check` (file order, dark to light) prints each step's OKLab chroma and exits 1 with
`ramp_chalky` when the top step has under `--ratio` of the chroma below it: lights washed toward white. A white
glint is a separate specular colour, not a ramp step. Opt-in: no recipe or `make` output changes.

`overlap` is the silhouette gate for a repaint over a guide render (SpriteCast's fit-back check, github.com/
Sunghwan0112/spritecast, MIT; tested 2026-11-17). The guide's silhouette is its alpha; a repaint without
transparency is keyed from its border colour, opened, specks dropped and holes filled. It reports `iou` (raw) and
`iou_fit` (the repaint's bounding box scaled onto the guide's): pass at 0.85 or more, warn from 0.70, fail below
(exit 1). In the test, img2img over the clay kept solid props at 0.93-0.98 (barrel, crate) and thin ones at
0.66-0.85 (table legs, lamppost: read warn as "look at it", not a reroll); depth control alone drew a table at
3x scale (0.08, fail) and a crate off-centre (0.135 raw, 0.92 fitted, so it only needs moving).

Colour match after a repaint is the palette step, not a new command: `palette` with `from:` the set's sprites (or
the source sprite) maps every pixel to the nearest set colour, so a repaint lands on the set's palette. If the
repaint came out paler than the set (img2img over clay does), the nearest colours are the set's pale ones; repaint
at a lower denoise or with a colour reference rather than stretching the tones in code.

`shadow` writes `<stem>_shadow.png` and `<stem>_anchor.json` for a 2D prop (SpriteCast's shadow and anchor
outputs, own code). The anchor is the centre of the lowest opaque row's span at its bottom edge, in pixels and
normalized, with ready values for Phaser (`setOrigin`), Godot (`Sprite2D` `offset` with `centered`) and Unity (custom
pivot, y up). The shadow is a contact ellipse centred on the anchor, as wide as the bottom 15 % of the silhouette
times `--width` (default), or with `--shape cast` the silhouette laid flat behind the base; `--style pixel` gives one
flat alpha for pixel art, `soft` a blurred one. Draw it below the sprite at the sprite's top-left plus
`shadow.offset`. `--guide` takes the silhouette from the clay or depth render when the sprite has no clean alpha.
On the 1024 px D2 repaints (barrel, crate, lamppost) the shadow centroid landed on the anchor to 0.1 px; an
isometric crate's lowest row is one corner pixel, so its anchor is that corner.

## How each step works

- **snap**: colour steps over 24 between neighbouring columns (and rows) are summed per edge. For each candidate
  scale from 2 to 64 (1% steps) the edge positions are summed as phases; the true pixel size and its divisors
  line up (coherence near 1) and its multiples do not, so the largest scale near the best coherence wins, refined
  to 0.05%, and an integer that fits as well is taken exactly. A few edges line up with some period by chance, so
  fewer than 8 edge positions, or a best coherence under 0.5 or 2.8/sqrt(edges) (random edges reach about
  2.6/sqrt(edges) one time in 20), means no grid (scale 1). One axis with no grid takes the other's scale only when
  that one rests on 16 or more edges. A real 16 px sprite has about 10 edges at coherence 0.94 to 0.95, just inside
  the line: do not raise it without a fixture that small (L-061).
  A second detector then checks that answer, since hard steps vanish in a blurred or compressed enlargement and a 1%
  scale step is too coarse for a wide one. It takes first and second colour differences along each axis, looks for
  the frequency that repeats best over the whole length and over short windows, and keeps a pitch only when moving
  the grid by half a cell makes the cells clearly less even (`contrast`, 0 good to 1 none). It wins only where the
  two disagree on the native size (`pitch_source: "spectrum"`); paintings, native sprites and the lattice of a sprite
  sheet keep the first answer. Before both, `refit` tries every size from 12 cells up on the whole picture: keep the
  cell centres, enlarge them again smoothly and compare. At the true size almost nothing is lost and one cell more or
  less loses a lot, so it also reads plain drawings with few edges. It needs the full canvas; crops go to the second
  detector. On their even grids a cell takes the median of its inner 30%, where a smooth
  enlargement still has its own colour. On 1,204 damaged upscales the second detector finds the exact size of 85%, the first 27%.
  Last, `snap` looks for lines that bend (`pitch_source` and `grid` `"bent"`): the rhythm of single rows and columns gives
  the spacing, the smoothest path that keeps the edges on the lines gives their course, and the picture is pulled
  straight along them before it is read. It wins only where its cells are clearly flatter than the even grid's, they
  measure 2.8 px or more, and hardly any detail is narrower than a cell, which rules out sheets of native sprites.
  A sheet whose parts repeat (frames, copies of a tile) gets one more look, since its layout alone puts every edge on
  fractions of the spacing: when one copy has runs much shorter than the cells found and does not give the same cells on
  its own, the sheet comes back unchanged, or takes the copy's cells if those fit (`pitch_source: "one copy"`). `one_copy`
  and `sheet_scale` in the result name the copy's size and the cells that were refused; `--scale` overrides both.
  A sprite with hard alpha and up to 64 colours is checked by its edges too: when most of their straight pieces, or nearly
  all the steps in one direction, are much shorter than the cells found, those are the slopes of a finished drawing, and it comes
  back unchanged (`fine_steps` holds both shares, `seen_scale` the refused cells). An opaque picture gets no such look, so cut a plain sprite out before `snap`.
  Still weak: lines that wave and drift at once on a sparse drawing, often one cell off; `--scale` keeps an even grid.
  Each block keeps its inner 60% and takes the most common colour at 5 bits a channel, averaged inside that bin:
  the block's own colour, not a blend of its neighbours.
- **palette**: nearest colour in OKLab (distance follows how different colours look). Median cut is
  deterministic. `merge` (after palette-snapper, MIT, https://github.com/Hugo-Dz/spritefusion-palette-snapper) walks
  colours by frequency and merges OKLab near-twins into the commoner one, so no colour is invented.
  `cluster` (k-means, hue counted 1.5 times, small parts weighted up) stays nearest to the source: at 16 colours 4% of a
  sprite's pixels end up clearly off, against 10% for median cut and 8% for `merge`; below about 10 colours the three
  differ less. Ordered dither adds the Bayer cell's offset before the match (`srgb`), or picks between the two
  nearest colours by the Bayer threshold against the pixel's position between them in linear light (`linear`).
  An ordered pattern is seen as the average of its light, so its mean belongs in linear light.
  Both `palette` and make's palette step report `shift`, what the snap did to the colours: `mean_de` (OKLab
  distance x 100; about 2 is just visible), `l_p5` (the darkest 5 % lightness before and after: a palette with no
  near-black lifts the darks while the mean stays low) and `hue_areas` with the five largest `areas` (box, px, the
  mean colour it `was`, the commonest colour it is `now`). A pixel moves when both colours are coloured (chroma
  0.03+) and their hues differ by 30 degrees and 0.04 in a, b, or one is near grey and they differ by 0.07; an area
  counts from 30 px at a 360 px shorter side, scaled by area, at least 4 (limits after pixelcore, MIT,
  https://github.com/xikhar/pixelcore). A mean can hide a whole lamp pool: a warm pool snapped to a cool palette
  measured mean 3.9 with one 885 px area gone blue-grey. Fix it with a ramp for that hue or a larger budget, not
  dither; `--hue-gate` (recipe `"hue_gate": true`) fails on any area. Read it on the undithered snap.
- **clean**: `orphans` gives a pixel with no same-colour 8-neighbour its neighbours' most common colour; a lone
  speck is cleared. `thin` removes the inner pixel of a two-pixel run of the outline colour (default the darkest
  colour) where it meets transparency. `outline` recolours the edge pixels (opaque, touching transparency on a
  side); selective picks, for each, the palette colour nearest to its own colour darkened by 0.08 (lit side) or
  0.22 (shadow side) in OKLab lightness. `corners` removes the redundant pixel of each stair step in a one-pixel
  line (an L of three pixels whose arms step on in opposite directions): it takes the colour on its outer
  diagonal, so the line stays 8-connected, its ends stay and real corners (arms at right angles) stay.
- **swap**: exact colour-to-colour replacement on opaque pixels of one PNG or every PNG in a folder (sheet frames),
  by a JSON map or by index between two palette files (file order). Exits 1 and lists any opaque colour the map
  leaves out. Two colours mapped to one merge those parts; to recolour one part alone, give it its own colour first.
  Uses: enemy tiers, team colours, night tiles.
- **crop**: tight to opaque pixels, centred across, bottom-anchored by default so sprites share a baseline.
  `stray_alpha` in the result means near-invisible pixels widened the box, away from the sprite or as haze all round
  it: crop again with `--floor 16`. That also cuts the faint end of a glow, so on a soft sprite erase the strays
  instead. `faint` means nothing in the picture is really visible.
- **tile**: the copy rolled by half a tile has edges that continue each other; pixels near the edge come from it,
  pixels in the middle from the original, crossing over through a Bayer pattern, so no colour is new.
  A variant of an autotile (blob) sheet that must mix with the original keeps each tile's outer band (4 px at 48 px
  tiles) pixel-identical and re-lays only the inside, never over the outline's shading ring. Seasonal recolours take
  their grass mask from the base sheet (L-089).

## Checking views

- **halo**: a cut-out made elsewhere may keep its old background as a blend in the edge pixels. `halo` tests the edge
  for white, grey, green, magenta and blue (or `--colour`), names the best match and exits 1 when at least a fifth of the
  edge carries it. `--view` shows the sprite on black, white and magenta with those pixels marked; `--fix` drops them,
  one pass (a second pass eats into the sprite), and exits 1 when `share_after` is still over the limit.
  It sees a rim one or two pixels wide (`rim_px`): snap a big cut-out to native size first. A black background cannot be told from a dark outline. When you still
  have the uncut render, `bg --fringe 2` is the better repair.
- **motion**: `regions` lists where a strip changes (box, pixels, on how many steps), `strays` the specks of up to 3 px
  that a contact sheet hides, and the picture shows how often each pixel changes. `--still` boxes fail when anything in
  them moves: a face, planted feet, the ground line of a model's frames. `--once` for a clip that does not loop.
- **A part as a mask** for `layers`: a rough box around the part and comfyui-gen's `sprite_mask.py` (SAM 3.1 on a local
  ComfyUI). On 16 composites with a known part the overlap was 0.86, against 0.67 for the rough box alone; a part mostly
  hidden behind a hand fails, so look at the mask first. Words work for "hair" and "head", not for "arm".

## Item sheets

Icons, food, loot, small props: ask an image model for one sheet of 16 instead of 16 renders, so they share light, outline
and pixel size. A prompt that gave a clean grid eight times out of eight (Z-Image Turbo, 1024 x 1024): "Pixel art sprite
sheet: a 4 by 4 grid of sixteen separate small items, four rows and four columns, evenly spaced with wide empty gaps, on a
flat solid bright green background, chunky pixels, dark outlines, no grid lines, no text, no shadows. First row, red
things: health potion, ruby, apple, red mushroom. Second row, blue things: ..." Take magenta when the items are green.

`pxw.py items sheet.png out --sheet 4x4 --names potion,ruby,...` then finds one pixel size and one palette (`--colours`,
`--palette`) for the whole sheet, keeps every item whole and writes each on the same canvas (`--size 32x32`, default the
largest item), plus `_sheet.png` and `_palette.gpl`. Cutting first and snapping each cell gives every item its own pixel
size. It exits 1 and names the cells that are `missing`, `cut_off` by the image edge, `joined` (two things that touch),
`off_grid` (the sheet is not the grid you said) or `too_big`. Three lists are for your eye:

- `background_inside`: on white or grey, a patch of the background colour inside an item. An egg keeps it, a ring should
  not: `--holes 1` cuts such patches out of the whole sheet. On a coloured background they are cut without asking.
- `alike`: two items that show the same thing; models repeat themselves.
- `several_pieces`: more than one large piece in a cell.

Read `_sheet.png` against the names: the model may draw an axe where the mace should be, and no gate sees that. Items come
out 15 to 29 px on the longer side from a 4x4 sheet at 1024; for more detail ask for 3x3.

## UI kits

One template of named rectangles cuts every sheet with the same layout, so a new sheet is a new skin:

```json
{"size": [256, 192], "parts": {"panel": {"rect": [8, 8, 96, 72], "margins": [8, 8, 8, 8]},
 "button.normal": [112, 8, 64, 24], "button.hover": [112, 40, 64, 24], "icon-coin": [88, 144, 32, 32]}}
```

1. Draw the layout as flat boxes on magenta, at 4 times its size, and let an edit model restyle it: "Redraw every element of
   image 1 as carved oak with iron corners. Keep every element at exactly the same place and size, on the same flat pure
   magenta background". Then `snap sheet.png s.png --scale 4 --offset 0,0` and `bg s.png clean.png --key auto`. A pink or
   purple skin needs a green ground. Always give `--scale`: the model draws parts of one sheet with cells of 4 to 9 px, so
   without it `snap` answers for some of them only.
2. `uikit clean.png kit.json out --view v.png` writes one PNG per part and `out/kit.json`. A shape goes whole to the rectangle
   that holds most of it, because models draw 1 to 3 px over the line; more than `--reach` fails. The part's canvas then
   grows, `at` says where it starts against the rectangle, and all states of a part (`button.normal`, `button.hover`: the
   dot means state, so icons take a dash) get one canvas. `margins` are for the grown canvas.
3. It exits 1 on an `empty` part, shapes `joined` across two rectangles, `loose` ones outside all, and `uneven_states`.
   `states_look_alike` is a hint: models tend to give normal, hover and pressed the same look; shift their colours with
   `swap` or draw them. `will_smear` counts the columns and rows between the margins that differ.

No template yet: `uikit clean.png --propose kit.json` writes the rectangles of the shapes it sees; name them.

## Tile families

One ground tile repeats as a visible grid however clean its seam. Wrap it (`tile`), then:

1. `tilecheck grass.png` names what will show when it repeats: `seam`, `dark_ring` or `light_ring` (the border lighter
   or darker than the inside), `gradient` (light baked across it), `bold_spot` (one thing that will repeat as an icon,
   at `spot_at`). These are warnings: a paving slab has a real border. `--strict` makes them fail. `lone_share` is
   reported only.
2. `tilevary grass.png family --count 4` writes variants. The border ring stays the base's, so any tile fits beside any
   other; the inside is another part of the same texture, joined where the two differ least. No new colours.
3. `tilelay map grass.png family/*.png --feature flower.png` writes `tiles.png`, `tilemap.json` (the `tileset` layout:
   `[tile, flipX, flipY]` per cell, row by row) and `preview.png`, the naive repeat on the left. No cell repeats its
   left or upper neighbour; feature tiles stay rare and apart. `repeat` is how much the ground looks like itself one to
   three tiles over (1: the same tile everywhere, about 0.5 with four variants).

With an edit model: `tilevary --mask` also writes the area it may repaint (white). Give the repainted tiles back with
`tilevary grass.png family --from a.png b.png`: they get the base's ring and colours. A flower or a crack that needs its
own colours: `--keep-colours`, then pass it as `--feature`. Only what was really repainted is taken; the slight shift such
a model gives every other pixel is not. Enlarge tile and mask to the model's size with hard edges (32 px to 1,024), and take
the answer down with `snap edit.png a.png --scale 32 --offset 0,0`. Ask it for one thing to add. Asked to rearrange the
ground, FLUX Klein gave the same tile back four times of four (`same_as the base`); for that, leave out `--from`. Tiles made elsewhere go through
`tilecheck grass.png a.png b.png`, which fails on a changed ring, a mean colour more than 2 away (OKLab x100), a colour
the base lacks, two tiles that are the same, or a hard edge between any two.

## What glows and what shines

`normals sprite.png out --materials m.json --relit` also writes `<name>_m.png` (red glow, green roughness, blue metal), `<name>_e.png`
(the glowing pixels alone) and `<name>_dark.png`: the sprite, a dark room with the normal map, the same with the materials.

```json
{"flame": {"colours": ["fff0a8", "f8b84a"], "glow": 1, "box": [30, 20, 12, 14]},
 "steel": {"colours": ["6c7488", "9aa4b8", "ccd6e4"], "rough": 0.35, "metal": 1}}
```

- Name the materials with the user; a yellow pixel can be a flame or a trim. `box` ([x, y, w, h] in the cell) keeps a colour that two
  parts share to one of them; `areas` in the output shows where each material was found.
- It exits 1 on a colour the sprite lacks (`absent`) and on pixels in two materials. The rest is matt: glow 0, roughness 1, metal 0.
- Unity 2D: the maps as secondary textures `_NormalMap` and `_MaskTex` of the sprite, and one global light of the style "Multiply with
  Mask", intensity 1 less the room's light: the glowing pixels then show in their own colours. "Additive with Mask" adds white and burns
  them out. Tried in Unity 6000.7 (URP 2D); the normal map is right there for light from all four sides and with `flipX`.
- Green and blue are where glTF has roughness and metal; the 2D renderer reads neither. Godot's CanvasTexture takes no glow: put `_e` on a
  second, unlit sprite above (from its documents, not tried).

## Hexagon tiles

`hextile grass.png hex.png --map look.png` makes a pointy topped tile of 32 x 32 from a texture; `--flat` lays it on its side,
`--size WxH` takes another size (pointy: an even width and a height that divides by 4; `--flat`: the other way round). Equal width
and height give clean 2:1 sides. Every pixel of the plane belongs to exactly one tile; `next_tile` holds the two steps for the engine.

- The ground is joined where the texture differs least, in its own colours. Give a texture larger than the tile (tile plus
  `--band`, a quarter of its width by default) or one that wraps.
- Boards, bricks and other rows only meet when their spacing divides 3/4 of the height (pointy: 24 px for a 32 px tile, so rows
  of 4, 6, 8 or 12 px). With `--flat` on a texture with level rows it has to divide half of the height, 16 px. Otherwise the
  rows break inside the tile.
- `seams` names pairs of sides whose step is stronger than the same outline gives anywhere else on that ground. It sees only
  the outline, not a break inside the tile, and misses quiet cuts, so look at the `--map` picture.
- `hextile tile.png --check` does this for a finished tile and exits 1 on a seam, on `missing_px` or on `extra_px`.

Each tile repeats; variants that share a border are for square tiles only (`tilevary`).

## Rules from the books (2026-10-25)

- Detail under about 2 px at sprite size aliases when snapped: take it out of the brief or the render first, or
  choose a larger native size (Computer Graphics: Principles and Practice, 3rd ed., section 25.4).
- Draw a line and the fill it borders from one mask, never two separate rasterisations, or gaps and overlaps
  appear along the edge (Gambetta, Computer Graphics from Scratch, "Filled Triangles").
- Dither only between neighbouring, low-contrast ramp steps; never between far-apart colours, on small sprites or
  on parts that will animate (Azzi, Pixel Logic, pp. 111-120).

<!-- method: SLYNYRD Pixelblog (slynyrd.com), harvested 2026-12-05, written fresh -->
## Ramps, iso lines, parallax and screen size (SLYNYRD Pixelblog, 2026-12-05)

- A ramp rises in lightness on every step; saturation peaks in the middle, not at an end; no step below the top
  is both near-full saturation and near-full brightness (it burns); the darkest two steps should not be fully
  saturated; hue drifts at least about 8 degrees from dark to light. `ramp --check` reports each (only burn and
  a lightness reversal fail). `ramp --wheel 8 --desat 0.25` turns one good ramp round the hue wheel, rows of the
  same lightness per column, plus a muted block from the middle steps: a whole palette from one ramp.
- Iso lines are 2:1: every inner run along a diagonal edge is exactly 2 px (first and last may be partial).
  `isolines` names each segment that breaks the rhythm; `--tile 32x16` also checks a diamond against the lattice
  and its mirror images. `isocircle` draws a 4-way symmetric top-plane ellipse (w x w/2) or a sheared side circle.
- Parallax: make the canvas width W the loop length; a layer k screens wide moves k px a frame, so all layers are
  home at frame W. Pick W with many divisors (96, 120, 144) for more speeds and overlay cycles. Depth only sells
  when the still already has atmospheric perspective: far layers lighter, flatter in contrast and bluer.
  `parallax` renders the loop and warns on seams, slower-near layers and far layers with more contrast.
- Native resolution: pick one that scales by a whole number onto the target displays (320x180, 480x270, 640x360
  for 16:9) and is a whole number of tiles; a hero about 10-20 % of the screen height leaves room to see ahead.
  `screen` reports the scale or the letterbox bars, the sprite's tile box, margins and share of the screen.

<!-- method: saint11 pixel art tutorials (saint11.art), harvested 2026-12-05 as GIF cards, written fresh -->
## Materials and lines (saint11 tutorial cards, 2026-12-05)

- Metal: cool, less saturated lights and warm, more saturated darks, with a hard jump between them; ice is a
  pale cool ramp with white glints; slime and goo need only about 4 tones plus a highlight. Gold keeps warm lights;
  the shading order and fourteen materials, with one artist's variants marked (an all-blue steel): [materials](materials.md).
- Lines: keep a regular step pattern (1-1-2-1-1-2, not 1-3-1-2); on a curve the steps shrink toward the
  flattest part. No 2x2 block of one colour inside a line.
- Backgrounds: the sky takes 2 colours or fewer, a far layer 3; far layers carry less contrast than near ones.

## Anti-alias, colour, shading and export (pixel-grimoire posts, 2026-12-05)

- Anti-alias only steps of 2 px or longer, its value between the two colours it joins, strip as long as the step;
  look for parallel bands after shading and turn the gradient to follow the slope. `aa` flags a halftone outside
  its two colours' values, anti-alias on 1:1 steps, and concentric bands.
- Keep big areas muted with saturation in small details, and at most about 3 hue families; `tells --colour`
  reports both (warnings only).
- Shade from one chosen light: each flat face gets one colour, curved faces ramp only along the light, and
  `aw_pixel.pillow: true` in the make report means the shading follows the outline; repaint it.
- Coloured inner lines, black silhouette: keep the outer outline black (double it from 64 px up) and give inner
  lines a darker shade of the darker neighbouring fill; keep lines dark between very different shapes.
  `clean --square-lines` fills diagonal-only joins (the mirror of `--corners`).
- Export: engine files stay 1x PNG (the engine scales, sequences or sheets, never video or JPEG); previews scale by
  a whole number only, and to fit a slot use the largest whole scale below and pad the canvas.

## Learning from the human's edit

<!-- harvestwright: 1yj8lh0 https://www.reddit.com/r/ClaudeGameDev/comments/1yj8lh0/how_im_building_my_game_with_claude_code_and_my/ tier - 2026-12-14 (touchup loop; method only) -->
A solo developer's account (r/ClaudeGameDev post 1yj8lh0, 2026-12; field report, unmeasured) closes the loop after
every sprite: the human finishes it by hand, the agent studies what changed, they talk about why, and the agent
writes the agreed lesson into the project's own pixel-art rules file, which every later art prompt reads. Rules
then grow from real corrections instead of guesses.

1. Keep the agent's delivered sprite (`out/<id>.png`) and the human's finished copy apart; overwrite neither.
2. `pxw.py touchup out/<id>.png finished.png --diff d.png`, both at native scale (snap or crop first when sizes
   differ). It tries a left-right mirror and shifts up to `--shift` px (default 2), keeps the alignment that
   explains the most pixels, then reports `removed`, `added` and `recoloured` pixels; `swaps` (from, to, pixels,
   `share_of_from`, `from_gone` when the old colour left the sprite); `colours_dropped` and `colours_new`;
   `orphans_cleared` (lone pixels of the agent's version that the edit changed); `rim_share` (edits on the
   silhouette rim); and up to `--top` changed `regions` with box and kind. `hints` names the likely rule (mirrored:
   light side or facing; moved: anchor; a colour replaced everywhere: a palette choice). A report, never a gate.
3. Show the human the diff and ask why for the biggest items, one question each; never guess the reason.
4. Write each agreed lesson as one rule in the project's art rules file, naming the sprite it came from. A rule that
   holds for every project (a recipe default, a clean step) is a pixelwright change instead.
5. Before the next sprite, read the rules file and carry it into the recipe (`clean.light`, `palette: from:`,
   `crop.anchor`) as well as the prompt.

On four code-drawn edits (a mirror, a 1 px shift, up to 4 cleared stray pixels, one colour swapped, up to 3 rim
pixels added) `touchup` named 28 of 28 planted facts; `locality` reports changed shares only and named none.
The same account found that image models draw big pictures (backgrounds) well and small props (bottles, quills)
badly enough to redraw all but the shape: for small props try the code-drawn route in the hub skill first.

## Built-in palettes

Only `pico-8` (CC0) ships. Lospec palettes have their own licences; download the `.hex` from the palette's page
yourself and pass the file. `pxw.py` makes no network calls.
