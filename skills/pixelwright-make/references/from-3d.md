# Pixel art from a 3D model

Read this when a sprite must turn, or when a 3D model already exists. The model holds the shape, so eight facings show
the same tank; an image model asked for eight views gives eight tanks. Factorio's objects are 3D renders laid out as
sprites (R-20261225-1); the palette and the pixel grid on top are ours.

```
pw.py directions tank.glb --out renders --directions 8 --canvas 64 --parts barrel=barrel_,team=team_   # polywright
pxw.py rendersheet renders out --name tank --keep barrel --tint team
```

## Which route

| Situation | Route |
|---|---|
| A model exists, or the unit needs 8 or more facings, or many frames per facing | this one |
| Top-down car, crate or tree, no model | `pxw.py stack` (slices), `carve` |
| A character that lives from its drawing (faces, hands at 32 px) | draw or generate it, `dirs`; a render reads as a doll |
| One still, no turning | render or generate one image, `pixelize` |
| Dozens of smooth rotations of a plain body (rocks, coins) | few images plus `--passes ...,normal` and a light in the engine |

## What rendersheet does

1. **One grid.** Every image is cut into the same cells, `render_scale` pixels wide. Nothing is cropped or centred per
   image, so the pivot stays on one pixel and the unit does not hop when it turns.
2. **One palette**, learnt from all renders together (`--colours 16`), or `--palette` (a name, a file, `from:` the
   set's sprites). A small part gets its share, so a stripe or a lamp keeps a colour. Versions of one model in separate
   sheets (another load, another weapon) need the same `--palette from:<first sheet>`: learnt one by one, the shared body
   changed about 3,000 of 20,480 pixels per picture, with one palette 13 at most, and those pictures can be stored once.
3. **A vote, no blending.** A pixel takes the part that covers most of its cell, then that part's commonest colour.
   Hue counts double: by brightness alone a dark grey antenna turned hull green and vanished.
4. **`--keep barrel,antenna`**: a thin part wins a pixel from 30% cover up, and its colour is voted over the
   neighbouring cells, which takes the glitter out of a shiny rod.
5. Lone pixels join their neighbours (`--no-settle` leaves them), then `--outline auto|HEX` if asked for.

## What it writes

| File | Use |
|---|---|
| `NAME.png`, `NAME.json` | the sheet; cell size, pivot, facings, position of each `FACING_FRAME`. A still model is one row; with frames, a row per facing |
| `NAME_shadow.png` | black at `--shadow-alpha`, own cell size and pivot. Draw all shadows first, then all units: a shadow baked into the sprite falls on top of its neighbour |
| `NAME_tint.png` | with `--tint`: the team parts in grey. Draw it over the sprite, multiplied by the team colour |
| `NAME_normal.png` | when the renders have a normal pass: green up, camera space, for lights in the engine |
| `NAME_preview.png`, `NAME_turn.gif` | look at these |

## Gates, then look

Exit 1: soft alpha, a colour outside the palette, an empty image, a body that touches the canvas edge (render again
with a larger `--pad` or `--canvas`). Warnings: `no palette colour is near PART` (raise `--colours`, or add the colour
to the palette) and `the same picture for neighbouring facings`.

Then read the preview at full size, facing by facing: thin parts whole in all of them, the light from one side, no
glitter on diagonals. The first version of this command passed its gates with a missing antenna.

Too busy at this size? Change the model, not the pixels: fewer materials, thicker rods, larger wheels, no textures.
Repaint by hand only when the model is final, because a new render replaces the sheet.

## Beside painted sprites

A render with flat materials looks like plastic next to a set with rivets, grime and dark outlines. Let an image model
repaint one render per state (closed, open) in the set's style, and polywright's `pw.py project` (1.8.0) puts the paint
back on the model, so every pose carries the same one. Then `rendersheet` as above, with `--colours 56` and a near-black
`--outline`. Seen on a lander of 38 poses: at most 9 of about 2,600 hull pixels changed between poses.

Moving object (a landing, a crane)? Render each distinct pose once. Travel, holds, exhaust and dust are added to the
sheet on the pixel grid; an object that travels in 3D shifts its edges by part of a pixel and shimmers. Parts under
2 game pixels (slats, small cells, a thin arm) scramble or vanish: thicken them, or name them in `--keep`.

An object that enters from outside the picture: keep it whole in every frame. Never let the frame's top edge cut it; the game
may show more sky than the frame has, and the object then slides out of an invisible line in the open. Cap its height at the
highest place where it fits, let the engine lift the sprite by the rest, and start as high as the view's real top needs. On the lander
the game showed 550 px above the ground and a frame had 384. A mock-up whose sky ends at the frame hides this: record the game.

Measured on a test tank, eight facings at 64 px: `pixelize` image by image gave eight sizes and 110 colours;
`rendersheet` gave one size and 16 colours at most.

## Renders from another program

Any renderer works: put `beauty_N_000.png` (facing, frame) in a folder, transparent, each `canvas_px` times
`render_scale` large, with this `directions.json`:

```json
{"passes": ["beauty", "id", "shadow"], "canvas_px": [64, 64], "render_scale": 8, "pivot_px": [32, 38], "frames": 1,
 "directions": [{"name": "N", "facing_deg": 0}, {"name": "E", "facing_deg": 90}],
 "parts": {"barrel": [255, 0, 0], "team": [0, 255, 0]}, "shadow": {"canvas_px": [78, 51], "pivot_px": [32, 27]}}
```

`id` images show each part in its flat colour from `parts`, without anti-aliasing. `id`, `shadow` and `normal` are
optional; `--keep` and `--tint` need `id`. Turn the model, never the camera: with a turning camera the light turns too.
