# Effects
<!-- harvestwright: sadfacerl-rain https://www.deviantart.com/sadfacerl/art/Animation-Tutorial---Rain-794696393 blog - 2026-12-05 (TestRain / Weather; written fresh) -->
<!-- harvestwright: 1yko42b https://www.reddit.com/r/PixelArt/comments/1yko42b/time_on_pause/ post - 2026-12-14 (Snow under a lamp; written fresh) -->

Checked 2026-10-23 against `sw.py` 0.5.0 (`pxw.py` since 0.6.0). Every track: `effect`, `region`, optional `curve` (one value per frame;
missing = 1.0 every frame). Tracks run in order on a copy of the still, so a later track sees an earlier one's
pixels, except `shift`, `scroll` and `rotate`, which copy from the still unless the track sets `stack: true`; then they copy from the frame so far, so a `shift` after a `scroll` carries the scrolled pixels (L-015). Colours in parameters are `[r, g, b]`. Output colours are snapped to the region's ramp (its `select`
pixels plus `extraColours`) or the full still palette, so no stray colour appears.

| Effect | What it does | k means | Parameters |
|---|---|---|---|
| `pulse` | pushes lit pixels toward a hot colour (glow, flare, blink, chase) | strength now | `hot`, `strength` (0.8) |
| `spill` | additive light on the surface around a source box, falling off | strength now | `source` box, `tint`, `radius` (10), `strength` (0.5) |
| `darken` | desaturate and darken (power off) | 1 = fully off | `amount` (0.55), `desat` (0.7), `ramp` (snap to region ramp) |
| `glint` | bright diagonal band sweeping across; `scan` makes it a level band moving down (a scanline glint over a floating object; add `mirror` for its reflection) | band position 0 to 1 | `hot`, `width` (3), `slope` (1), `scan` (false), `strength` |
| `sparks` | 1 px sparks from a source, arcing and cooling | unused | `source` box, `bornFrames`, `colours` (hot to ember), `count`, `vy` (`[min, max]`, never one number, L-084), `gravity`, `seed`; `floor` (y) and `bounce` (0..1, default 0.45) make sparks hit the ground and skip along it |
| `dust` | soft cloud band at the base, thinning | density | `band` [y0, y1], `colour`, `opacity`, `cell`, `drift`, `seed`, `lumpy` (a different height per column; `assemble` sets it) |
| `puffs` | steam or smoke puffs rising, growing, thinning (2 shades, binary alpha) | unused | `source` [x, y], `bornFrames`, `colours` [light, mid], `life`, `vx`, `r0`, `grow`, `seed` |
| `brighten` | multiplies the region's own pixels brighter (or dimmer at k < 0), warm-tinted, so painted texture keeps its contrast; use instead of `pulse` on painted art (L-017) | gain now (negative dims) | `gain` (0.6), `tint` per-channel weights (`[1, 0.8, 0.5]`); `hotspot` [x, y] with `radius` (8) and `floor` (0.2) makes the light come from one point and fall off (a fire hottest at the back lights the walls and floor less with distance, L-023), `coreTint` (e.g. `[1, 1, 1]`) whitens toward the hotspot |
| `shift` | moves a part by whole pixels (recoil, drill, bob) | offset = k * `by` | `part` region, `by` [dx, dy], `behind` (`still`, `clear`, `plate`, `nearest`, `grow`), `soft` (`over`: a moved semi-transparent rim pixel is composited over what is behind it instead of replacing it, so it cannot punch a hole in a wall; also on `bend`) |
| `rotate` | rotates a part about a pivot, majority-vote sampling | degrees | `part`, `pivot` [x, y], `behind`, `plate`, `plane` (0.5.0: a part turning in a plane seen at an angle, `[[ux, uy], [vx, vy]]` or `{"rim": [[x, y], ...]}`; T = A R A^-1 about the pivot) |
| `model_rotate` | turns a painted part with a 3D render's ID and position passes: each part pixel takes the colour its body point has in the painted frame 0, folded into one sector of the part's symmetry; gaps show the plate; made at the render's size and downscaled | unused (frame i is render frame i, or `map`) | `frames` (render folder), `part` (model part name), `painted`, `plate`, `symmetry`, `axis`, `tol`, `hires`; see [Model rotate](#model-rotate) |
| `bend` | sways a hanging part about its anchor row: each row moves sideways by k * `amp` * depth^`power`, so the rail holds and the hem swings (cloth, hides, plants) | sway now, -1 to 1 | `part` region, `amp` px (2), `power` (1.5), `anchor` (`top` or `bottom`), `behind` (`nearest`) |
| `bands` | soft darker (or lighter) lines drifting along `dir`: cloth travelling over a loom, a belt or a stream on painted art, where `scroll` would need a periodic texture; the pixels stay put and only a multiply moves, at sub-pixel speed | phase 0 to 1 (one period) | `period` px, `dir` [dx, dy], `origin` [x, y] (continue a band from one region into the next), `width` px (1), `gain` (-0.2), `tint` |
| `cycle` | colour cycling: each region pixel holding a ramp colour steps along the ramp (lava, waterfalls, marquee lights); colours never leave the ramp, pixels off the ramp stay put. Idea from Pixel-Composer by Tanasart (MIT) | k * `steps` places along the ramp (0 to 1 is one loop) | `ramp` (`"auto"`: the region's colours dark to light, or a list of RGB), `steps` (ramp length), `pingpong` (false) |
| `twinkle` | rain-drop sparkle: motes over a box drift down a short slant, each a dot with a 1 px streak, then a plus (or x), then a dot again, phases spread so the field always shimmers (magic weapons, frost, enchanted items) | share of motes shown | `box` [x0, y0, x1, y1], `colours` [bright, dim], `count` (12), `life` (6), `loop` (12: set to the animation length so it loops), `fall` (0.5 px/frame), `slant` (0), `xShare` (0.35 of motes are x-shaped), `seed` |
| `scroll` | stripes or a belt creep along, wrapping with the period | phase 0 to 1 | `period` px, `dir` [dx, dy] |
| `spin` | a ball turns on its vertical axis (planet, moon, globe): the surface slides fast at the middle and slow at the rim, and the far side is the front mirrored, so one turn loops; paint it with flat or rim light. A tilted disc turning in its own plane (a galaxy, a wheel face) is `rotate` with `plane`; a 2-fold pattern loops in half a turn | turn 0 to 1 | `turns` (1) |
| `flow` | lava-lamp blobs drift inside a region (glowing crystal, magma, potion): travelling waves plus the still's own value, cut into the region's own colours with a 4x4 ordered dither; loops over k 0 to 1, and frame 0 already differs from the still (an idle loop) | phase 0 to 1 (one loop) | `scale` px (8), `speed` (1, whole cycles per loop), `hold` (0.5: share of the painted value kept), `seed`, `keep_ends` (true: outline and highlight stay) |
| `foam` | rapids: short white dashes travel down a stream (`streak` [1, 0] lays them across the current) and foam collars hug the upstream side of each rock, held in shape and flickering at the edges; only the water moves. On a real rapids loop, held-out half: 15.4% of water is foam vs 13.6%, 9.3% changes a frame vs 7.9% | on 0 to 1 | `rocks` region, `dir` (flow), `streak`, `count` (10), `dash` (4), `collar` (2), `churn` (0.9), `flicker` (0.1), `loop` (12), `colours` |
| `bolt` | lightning: 1-2 frames of a 1 px zigzag from `top` to `ground` with short forks, plus a flash of the region snapped to the scene's colours; each strike frame draws a new path | on 0 to 1 | `top` [x, y], `ground` row, `jag` (2), `step` (3), `branches` (2), `colour`, `flash` (colour or none), `strength` (0.5) |
| `dissolve` | random pixels (or `cell` blocks) eat the region: a fixed threshold per pixel, gone below k, so what went stays gone; run the curve backward to appear | share gone | `cell` (1), `to` (colour; default clear), `seed` |
| `wipe` | a flat colour block snaps across the region in `steps` hard jumps, no easing | share covered | `colour`, `dir` (right, left, down, up), `steps` (4) |
| `relight` | day to night as a stepped palette swap: each colour moves toward its `map` entry, or darker and toward `tint`, in `steps` hard jumps (one shade per colour per step; the gates allow them) | night share | `steps` (3), `map` [[from, to]], `dark` (0.5), `tint`, `tintStrength` (0.25) |
| `mirror` | a reflection below row `axis` of the frame as built so far (glints and flickers show in it), dimmed; `shimmer` px slides each row sideways in a loop (wet floor, water) | - | `axis`, `dim` (0.35), `shimmer` (0), `wave` (6), `every`/`gap` rows skipped, `loop` (12) |
| `billow` | a smoke plume with a fixed foot: round clumps rise, grow and drift (or, with `spine`, roll along a fixed bent plume), each shaded light to dark across 3-4 `colours`, no thinning (unlike `puffs`, which leave a vent and fade) | - | `source` [x, y] or `spine` [[x, y], ...] with `widen` (1) and `speed` (1), `clumps` (4), `rise` (1), `grow` (0.4), `drift` (0.3), `r0` (1.5), `light` [x, y], `loop` (12) |
| `stipple` | a figure made of dots re-scattered inside its silhouette each frame (spirits, holograms, particle figures) | density share | `colours`, `density` (0.3), `bg` (colour; default the still), `loop` (12) |
| `bokeh` | rising bokeh: filled dots and 1 px rings, 1 to `maxR` px, rising straight up at whole crossings per loop, changing colour as they rise and hidden near the top | on 0 to 1 | `count` (8), `maxR` (4), `rings` (0.4), `speeds` (2), `fade` (0.15), `colours`, `loop` (12) |
| `sway` | wind through a field (wheat, tall grass, leaves): pixels slide sideways by whole pixels, more the further from the root row, along a wave travelling across the field; nothing new is drawn. Real wheat loop, held-out half: error 0.075 vs 0.443 for `bend` swung back and forth | on 0 to 1 | `amp` (2), `wavelength` (24), `power` (1.5), `root` (bottom, top), `dir` (1), `loop` (12) |
| `fill` | a level rising bottom to top; empty part dimmed, hot level line | share full | `dim` (0.6), `hot` |
| `buildup` | construction reveal from the ground: weld seam, dotted outline above | share built | `weld` colours, `ghost` colour, `sparks`, `jitter`, `seed` |
| `assemble` | realistic construction ending on the still: parts arrive by crane, drone, trolley, telescope, hinge or on-site weld; drones leave motion trails; machines kick up dust where they work near the ground | unused (frames come from each step's `at`) | `steps` [{`part`, `how`, `at` [start, end], `from`, `dir`, `pivot`, `angle`, `drones`, weld: `ragged` (2 px), `speed` (4 px/frame), `seed`}], `machine` colours, `weld`, `dust` (2 colours, or false); made by `pxw.py assemble` |
| `site` | natural construction ending on the still, for a timber-framed, daubed, roofed building seen from above at an angle: stakes and string on the ground diamond, a fieldstone footing, corner posts and wall plates, the still's wall timbers then its infill rising course by course, the gable, ridge pole, rafters and laths, the roof laid from the eave up to the ridge, a ladder; site elements take colours sampled from the still (0 new colours) | unused (frames 0 to `siteFrames` - 1; the last is the still) | `roof` and `lumber` (region names), `groundBase` {left, front, right: {x, y}}, `wallHeight` px, `eave` and `ridge` [[x, y], [x, y]], `ladder` [foot, top], `rafters` (7), `timberValue` (0.55), `timeline` {stakes, footing, posts, timber, infill, walls, gable, rafters, roof, ladder: [start, end]; defaults scale from 30 frames}, `walls` ("logs": whole courses, faces in turn, no posts), `course` (3), `roofOrder` ("boards": side by side from the front rake), `board` (3), `seed`, `clip` (true: string, footing and ladder only inside the silhouette, posts and plates only on the walls below the gable, rafters and laths only on the roof, specks under 4 px dropped; false draws the full lines); made by `pxw.py assemble` with `"vocabulary": "natural"` |
| `arc` | electric arcs: jagged 1 px bolts along paths, a new shape every frame, glow pixels beside them | share of paths lit | `paths` [[x0, y0, x1, y1], ...] (lit in list order), `colours` [core, glow], `jag` (2.5), `flicker` (0.25), `seed`, `perfect` (true: clean one-pixel bolts, no L-shaped steps; off by default, on by default with `discharge`), `discharge` (start frames: each plays one 10-frame bolt that flashes, breaks up and dies out; a third colour is the flash) |
| `drone` | a work drone flying a path, bobbing, with a motion trail; optional torch arm to a weld point | position along `path` by segment (k < 0 hides) | `path` [[x, y], ...], `torch` [x, y], `torchFrames`, `machine` (give it colours the still lacks), `weld` |
| `cart` | a ground cart rolling a crate | position from `from` to `to` (k < 0 or > 1 hides) | `from`, `to` (x), `y` (wheel row), `size` [w, h], `machine` |
| `external` | pastes frames made elsewhere, inside the region only | unused | `sheet` (frame size = still), `map` (frame index list) |

`shift` and `rotate` use `region` as the zone the moved part may land in; include the travel. `behind: nearest` (the default for
`bend`) fills a vacated pixel from the nearest non-part pixel on its row, for painted art with no plate. `behind: plate`
needs `plate`, a repainted still (an inpaint of what is behind the part) of the same size. `behind: grow` (0.4.3)
grows ground into the hole from the texture around it (neighbourhood-matched, seeded by `seed`), from `growFrom` (a
region: the ground only) or the opaque pixels within `growRadius` (22) of it; the choice for painted ground under a
lifted object (L-031). For 1 to 2 px moves
`behind: still` (the default for `shift`) reads as a stretch and needs no plate.

Particle effects (`sparks`, `puffs`, `twinkle`) need a region with `"alpha": true` when they draw into empty sky.

Seeds make every run byte-identical; change `seed` for a different scatter.

## Patterns

- **Deck plates, not one stripe.** A full-width pad welded in 3 frames reads as a flat sweep (a reviewer: "too
  exactly even"). Split it into 2 or 3 plates (`<pad>0..2`), each its own `weld` step, starts one frame apart, `at` 4 frames.
- **Machines working on a building need their own colour.** Grey drones on a grey building vanish; give a `drone`
  or `cart` in a use animation a `machine` livery the still lacks (cyan: dark [20,40,60], mid [70,170,210]).
- **Sparks come from a tool, not from nowhere.** Put a `drone` with a `torch` at the sparks' `source` so the
  sparks have a visible cause (a reviewer: "sparks are randomly placed").
- **Charge reads as electricity, not sparks.** For a railgun or coil: `arc` rungs across the rails lit bottom to
  top, a cool `spill` on the barrel, one long `arc` up the channel on the shot frame (guard_post).
- **One spark, not a hum.** `arc` alone crackles for as long as it is on. For a single discharge across a gap (a
  switch, a trap, a coil letting go) use `"discharge": [2, 16]`, start frames at least 10 apart: a bolt, a second
  bolt over the first one's glow, a third in the flash colour (`colours[2]`, near white), a blank frame, the third
  bolt in three pieces, a blank, then the pieces shrink to one pixel. The blanks are the flicker, so pass
  `fxcheck --allow-blank`; with `--wisps`, a gap under about 15 px needs `--wisps 0.15`, since its last single pixel is
  over 5 % of so short a bolt, and one of a few px fails even that (beats from Rappenem's electricity card, artstation.com/rappenem; drawn fresh).

- **Use animations (a recoil, a press, a launch)**: anticipation first, a small move opposite to the action; the
  squash frame next to the stretch peak; a 1 px overshoot, then settle. A `shift` curve such as
  `[0, -0.3, 1, 1.15, 1, 1]` does it (Silber section 8.4; Azzi pp. 218, 223).
- **Hits** (Williams pp. 92-97, 301): a just-touching contact frame before the squash sells the hit; a fast strike
  is one elongated frame, not speed lines; a vanish leaves 2 to 3 trace pixels for a frame or two. A hanging or
  chained part on `bend` whips: cushion each end, the tip lagging the root by a frame.
- **Effect beats** (Dawe and Humphries, ch. 7): a flame is two nested teardrops, the inner one moving inside the
  outer, with a rare escaping ember; a laser is a bright core with a short build-up and a fade; a glow grows,
  holds and shrinks; an explosion is a flash frame, an expanding fireball, then smoke that outlives it.
- **Explosions and impacts, frame by frame** (R-20261109-4): 1 to 2 frames of white or palette-hot flash at full
  silhouette (longer reads as a stun state, not an impact); the fireball expands fast in 2 to 3 frames, eased out,
  and the hottest colours retreat to the centre as it grows; then the fire breaks into separate lumps that rise and
  cool through the ramp (white, yellow, orange, red, smoke grey) while their edges erode; smoke outlives the fire and
  dissipates by shrinking holes, not by fading alpha (binary alpha keeps the edge crisp). Bunch the frames at the
  start (fast) and hold the smoke (slow): 2 to 3 flash and fireball frames, 6 to 10 smoke frames. Make it in layers
  that an engine can reuse and scale: a big and a small fireball sheet, a big and a small smoke sheet, debris
  (`sparks` with gravity, 3 to 8 lumps for a small hit) and a ground scorch decal, each its own sheet, instead of
  one baked strip.
- Blink or chase: one `pulse` track per lamp, curves offset by a frame or two.
- Power-on (placement): `darken` on each emissive region with curves 1 to 0 in a believable order (control room,
  work lights, the machine), one dip back up for a flicker; `dust` at the base settling; the last frame is the
  still. Then `pxw.py buildup` for the construction frames in front.
- Natural construction (a medieval or village building, painted or pixel, seen from above at an angle):
  `pxw.py assemble <brief> <out> --plan plan.json` with `"vocabulary": "natural"`. The plan gives a `roof` polygon
  region, an optional `lumber` region (a plank pile that stands from frame 0), the `groundBase` diamond's left,
  front and right corners, `wallHeight` (px from the near ground line to the wall plate), and the `eave` and
  `ridge` lines; everything else in the silhouette is wall, split into timber (dark, or saturated and mid) and
  infill. Height is measured up from the near ground line, so the walls rise from the diamond. The command
  reports each part's pixels, the site colours it sampled and `idle_frames`; 30 frames at 12 fps read well. Check
  the timber split at zoom first: a light timber frame lands in infill and rises with it. A log building with a
  plank roof adds `"walls": "logs"` (`course` px, 3: every wall pixel laid whole, a log at a time, the left face's
  course then the right face's, each log from the front corner out; the gable's logs the same way; no corner posts
  or plates) and `"roofOrder": "boards"` (`board` px, 3: boards side by side from the front rake to the back, each
  whole from eave to ridge); the `walls` timeline key (6 to 17 of 30) replaces `timber` and `infill`. Trace the
  roof's top rim generously: a rim pixel left out of the roof polygon rises with the gable as a stray line (L-065).
- Construction (placement, before the power-on): `pxw.py assemble <brief> <out> --plan plan.json`. Split the
  silhouette into parts the way a real site would: weld the deck or pad first (`weld`, `dir: right`), roll
  ground-level prefabs in (`trolley`), lower big prefab modules on the crane (`crane`), fly small boxes and tanks
  in (`drone`), extend stacks and masts out of their base (`telescope`), swing arms and booms open (`hinge`),
  weld what is built on site (`weld`, `dir: up`). Overlap the steps; 14 frames read well before a 10-frame
  power-on. A pixel belongs to the first step listing it, so put small parts first and a broad catch-all last;
  the command reports `uncovered_pixels` (they would stand from frame 0). If a power-on track moves a part
  (an arm parking), drop it with `dropTracks` and let a `hinge` step do the motion.
- Furnace or forge: `pulse` the mouth, `spill` on the metal around it, `sparks` from the mouth.
- Battery or tank: `fill` on the cells with a `hot` line, then `pulse` the indicator.
- Conveyor: `scroll` on the belt stripes with `period` = the stripe spacing; a full curve 0 to 1 returns to the
  still, so it loops.

## Rules from use

What reviewers and failed gates taught. Read before writing tracks.

- **Size**: a part's far end travels at least 2 to 3 px, or it is lost at game zoom (L-004). A thin part under
  about 3% of the opaque pixels cannot carry a use animation at any angle: pick another part or add a track with
  area, never a bigger angle or a looser gate (L-018).
- **Particles**: a smoke or spark source needs 8 px of transparent sky above it inside the frame (L-005). Clouds are
  `dust` or `puffs`; fresh per-pixel noise each frame reads as TV static (L-003). Cut puff texture from a plume's
  densest paint: its soft edge makes rings (L-036).
- **Belts**: fit a `scroll` region to the belt alone at 12x with a 1 px grid; a loose shape moves the wall too (L-010).
- **Flares**: `strength` 1.0 and 3 to 4 graded hot colours in `extraColours`, since the snap gives a pulse only as
  many visible steps as the ramp has colours (L-006).
- **Lights on at rest**: `pulse` barely moves them; carry the motion with a warm `spill` on the surface around them,
  same curve. That reaches the 8% share only on a big lit area; small lights need a moving part (L-012). Keep the
  `source` box narrower than the region (the lamp column, not its whole band) and `strength` near 0.35 on a large
  region: a source as big as its region paints one flat tinted rectangle (L-013).
- **Painted fire**: `brighten` with `hotspot` at the deepest, hottest point, `radius` the distance from the back to
  the mouth minus 2, `floor` 0.15 to 0.25, `coreTint` [1, 1, 1]. Mask by what it is (saturated pixels plus the dark
  inner walls) inside an ellipse, 2 px edge ring at gain 0.25, outer stone lip at 0.12 or less, so the rim stays near
  its painted tone (L-023). White `coreTint` is for fire painted dark or dull; on fire already bright yellow it snaps
  to a pale grey blotch, so use gain about 0.6 and `coreTint` [1, 0.85, 0.45] (L-032). `brighten` multiplies, so an
  opening painted near-black stays black at any gain: it needs new paint (a lit keyframe through `external`) or
  another motion (L-033).
- **Parts set into a building**: `rotate` with `"behind": "still"` and a disc polygon on the real hub; the default
  punches holes in an opaque rim. `alpha: true` only against sky, or on a `shift` or `scroll` zone whose source has
  partial alpha (L-014). A rect region also turns the brace or wall behind a wheel, and no gate can tell: spin a mask
  made from the wheel's colour and radius, leave the rest on the plate, and fill rim gaps by angle (L-103).
- **What moves is already painted**: animate an object in the still before composing a new one, which reads as
  foreign however well it is shaded. A slow lift is 32 frames at 8 fps with a long rest and an eased lowering, over
  `behind: grow`. Compose a prop only when nothing in the still can move: contrasting tones, a shadow row, a cast
  shadow, no closed outline (L-027).
- **Soft edges**: a polygon cuts a painted part's soft rim and `shift` then leaves a line of holes. Take the mask from
  the part's connected alpha (flood fill alpha > 0 from inside it, boxed away from its neighbours and clipped where
  they touch) and the zone as that mask plus the travel (L-016). Move the rim along with `soft: over`; in a plate,
  clear the pixels behind rim pixels under alpha 200 and fill only the opaque ones (L-028). The gates see neither
  fault: zoom a moved frame at 10x over a flat colour.
- **Cloth and plants**: a gentle `bend` of small pale cloths changes 2 to 3% of a painted building and fails
  `noticeable`. Use it as a second track beside a motion with area or contrast, never with a bigger swing (L-022).
  Cloth that travels one way takes `bands` (gain -0.3, period 4, width 1.2), with the drape as a second region on the
  same period and an `origin` that carries the lines over the edge (L-029).
- **Dark openings on a cold still** (door, kiln mouth, window): give each dark pixel the colour of the nearest rim
  pixel, dimmed with its distance inside (0.8 at 1 px, under 0.1 by most of the half-width), a little darker
  under the top and lighter toward the floor, in the still's palette. A drawn back wall reads as a flat surface
  stuck in the hole. Under about 14 px across use a 1 px reveal of the rim's stone at half brightness, then a flat
  dark back with a slightly lighter bottom row (L-078).
- **One moving effect per pixel**: `shift`, `scroll` and `rotate` all copy from the still, so the last one wins
  outright. Compose both motions into a sheet and paste it with `external` on a zone covering the travel. An arm with
  a hanging load is `rotate` on the arm plus `shift` on the load by the wrist's offset, same curve (L-015).
- **Carts and cables**: a `cart` only where it visibly enters or leaves something, in its load's colours. Bring a
  cable or pipe in with `telescope`; `hinge` on a thin curve draws a solid wedge (L-011).
- **Frames you generate**: start from a copy of the still and clear only its opaque pixels. Transparent pixels carry
  colour bytes, and a canvas of zeros fails `rest_frame_identical` with nothing visibly wrong (L-053).

<!-- method: saint11 pixel art tutorials (saint11.art), harvested 2026-12-05 as GIF cards, written fresh -->
### From saint11's tutorial cards (2026-12-05)

- **Impacts and magic**: open with a one-frame contrast frame (dark or inverted), then a white flash, then the
  effect. Electricity alternates shapes and puts blank frames between bolts; `fxcheck` warns on blank frames
  between drawn ones; pass `--allow-blank` on such sheets (two blanks in a row still fail).
- **Squash and stretch keep the mass**: a squashed frame's opaque area stays within about 15 % of the rest frame;
  rigid parts (a helmet, a sword) do not squash. `pxw.py squash sheet.json --rest 0` checks it per frame.
- **Slow motion under 1 px**: move the light, not the silhouette; fade edge colours and slide line breaks instead
  of shifting the whole sprite. Water and idles move no cluster more than 1 px a frame.
- **Loops of different lengths** (water, crowds, torches): give each part its own loop with lengths that share no
  factor, and start repeated copies on random frames, so the whole scene repeats far less often.
- **Easing**: linear motion reads dull; ease in and out, and for attacks skip the middle frame (anticipation, then
  the strike already past its middle).

## Weather

- **Sparkle over an item** (`twinkle`): keep motes 1 to 2 shades from the item's cold highlight, never pure white, about 10 to 16 on a 64 px item, sparser at the box edges; dim arms on the plus so the centre reads as the drop. Loop = frames.

- **Rain** (`pxw.py rain OUTDIR [--bg scene.png]`): one 3 to 4 px diagonal streak crosses about 4 spots, each held
  3 frames (12 frames at 100 ms). Fill the sky by starting copies of that one drop on different frames, not by
  animating new drops. Keep drops only just lighter than the scene and in 2 or 3 shades; one rogue drop that
  shows for a single frame in a brighter colour adds life. The strip is transparent and tiles, so it overlays any
  scene; `--bg` warns when drops are too bright or vanish against light parts of the scene (then set `--base`,
  or `--adapt` to lift the scene pixel under each drop, for gradients and bright spots; the strip then fits that scene only).
  Method after SadfaceRL's rain card (CC BY-NC-ND 3.0), written fresh.

- **Snow under a lamp** (`pxw.py snow OUTDIR --bg scene.png --light x,y[,spread,reach,width]`): in a night scene
  snow shows only inside the light volume; outside it the flakes are still there but dark on dark, so leave them
  out. Flakes are single pixels falling straight down in two depth layers (most at about 0.6 px a frame, a
  thinner near layer about twice as fast, at 30 fps), no sideways drift, and each lifts the scene pixel under it, more where the light is
  stronger (about 2.3 x near the lamp than at the cone's edge: `--lift 0.8 --falloff 1.5`), so flakes take the light's colour instead of
  white. A lamp's cone starts as wide as its light bar and opens 45 to 65 degrees past its ends. The loop wraps
  through the lit band only, so it stays short. Measured from a lamp-lit snow loop on r/PixelArt
  ("Time on pause", 2026-12), written fresh.

## Natural construction

Beyond SKILL.md step 2. The gates pass all of these; judge the 1x and 3x rows.

- **Chimney, lantern, belfry**: follow it down at 8x. Notch it out of the roof polygon only when its masonry reaches
  the ground diamond; one on the roof slope stays in the polygon or it floats over half-built walls (L-066).
- **Odd shapes** (a field, a stump, a camp, a tower) take the natural plan too, never a home-made reveal line, which
  reads as a laser: pit mode with `floor` and `props`. What grew there (a stump, a tree) stands from frame 0, and only
  what people add arrives. Scaffold goes where a builder would climb. When no polygon separates a part (sails over a
  cap), use a `maskImage`: on a looping still, the pixels that differ between its frames are the moving part (L-092).
- **Eave and ridge run parallel**: rafters join matching points of the two lines, so opposite slopes cross them into a
  zig-zag. Put the ridge on the still's top roof edge and the eave on the same slope, lower by the roof's depth. The
  roof region must hold the whole roof, or the missed strip shows during the wall stage (L-105).
- **Low or wide sites**: no scaffold on fenced yards, docks or anything under about a third as tall as wide; it reads
  as wire. In a pit-order yard with a painted floor, a building standing on the floor goes with the rim, and props
  are for things against the sky, with `propGround` naming only them. Keep `"clear"` for bare floors (L-080).
- **Upgrades (`before`)**: look at the last five frames at 3x for old-roof scraps along the ridge and fragments in
  the sky. Once the roof has landed, show the still's pixels in the roof region and clear detached fragments in a
  post-pass. `rafters: 0` when they would cross open sky and no `roofFaces` covers it. Gates: `detached_pixels_late` reports the largest count of scrap pixels in the last five frames (pieces under 12 px the still does not show there), report-only unless the animation sets `max_detached_pixels`; rafters outside both silhouettes fail `drawn_outside_silhouette`, pixels on the old building's silhouette or a pole's do not. Scraps joined to the roof still need the zoom (L-082).

## Model rotate

For a part that turns (wheel, millstone, sail, gear) when a 3D model of the building exists. The render folder
holds `sprite.json` and, per frame (in the folder or its `frames/` subfolder), `id_NNN.png` (flat part colours),
`pos_NNN.tif` (16-bit RGB(A) TIFF of the visible surface's object-space coordinates, stored as
`(L / (2 * pos_extent)) + 0.5`; read with `tifffile`, since Pillow cuts 16-bit RGBA to 8 bit) and optionally
`beauty_NNN.png` (its alpha is the silhouette; without it the painted frame's alpha, else opaque). `sprite.json`
gives `id_colours.<part>` (linear, as Blender writes an emission colour), `pos_extent`, and optionally
`rings.<part>.arms` (the symmetry) and a `loop` entry with `rotate_axis`.

```json
{"effect": "model_rotate", "region": "wheel", "frames": "renders/loop", "part": "wheel",
 "painted": "paint/frame0.png", "plate": "paint/plate.png", "symmetry": 8, "tol": 0.03}
```

| Field | Meaning |
|---|---|
| `frames` | the render folder |
| `part` | the part's name in `id_colours` (`idColour` [r, g, b] in sRGB overrides it) |
| `painted` | frame 0 painted at the render's size (or any size: it is resized to the render) |
| `plate` | the same painting with the part painted out: what shows between spokes |
| `symmetry` | n-fold symmetry (8 spokes = 8); default `rings.<part>.arms`, else 1 |
| `axis` | `X`, `Y` or `Z` in object space; default the `loop` entry's `rotate_axis` |
| `tol` | model units: a body point counts as seen in frame 0 within this (0.03) |
| `posExtent` | overrides `pos_extent` (1.0 if neither) |
| `sectorOffset` | degrees where the canonical sector starts (180 / symmetry) |
| `filter` | `lanczos` (default) or `box`: box averages each block in linear light, with no dark halo outside a bright edge (Lanczos rings, and the palette step can turn the ring into a darker colour), at the cost of softer edges |
| `hires` | false skips writing the render-size frames to `<outdir>/<id>-<part>-hires/` |

Render one symmetry interval (a wheel with 8 spokes turns 45 degrees over the loop), with the last frame one step
short of it, and set `"rest": "none"`. Give the region from the ID pass: `"wheel": {"model": {"frames":
"renders/loop", "part": "wheel"}, "alpha": true}` covers every still pixel the part touches in any frame, grown by
`grow` (4) still pixels for the downscale's footprint. A pixel is written only where the downscaled frame differs
from the downscaled painted frame 0, so the rest of the region keeps the still byte for byte. `gates.json` reports
`model.<part>.unmatched_px` per frame: body points frame 0 never shows in any sector, filled from the nearest part
colour (L-041 to L-043). No pos pass: `rotate` with `plane` is the fallback for a thin part.

Build a level's loop from the exact file that was picked, with the tone references its still used, then compare
strip frame 0 with the still: only the moving part may differ, or the building jumps in colour when work starts (L-044).

## A hull burning through air, and the clouds it falls past

No command draws these; write them per project with numpy, on the sprite's own grid, and keep the script beside the art.

- **The sheath comes from the silhouette.** The wind blows against the fall. For each column take the hull's leading pixel, spread it sideways
  with a falling curve and push it out 3 to 6 px: that line is the shock. Behind it, a layer along the hull (distance to the
  silhouette) and a wake on the lee side, both torn by noise that scrolls with the wind and repeats over the loop. Fade the shock with
  distance from the hull, or its ends stand out as wings. It works for every pose of a turning hull without new art.
- **Hot metal belongs to the ship, not to the wind:** measure from the nose along the ship's axis, pick the step in the heat ramp from heat plus
  the sprite's own brightness, and leave the outline dark a step longer. It appears later than the flame and cools slowly.
- **Draw 4 strengths, not a fade.** A few drawn levels, stepped, stay on the palette; alpha fades do not.
- **One sheet, many gases:** draw in one ramp and swap the palette. Keep the core white and change only the cooler steps (orange in nitrogen
  and oxygen, rose to violet in carbon dioxide, violet in nitrogen with methane).
- **Shorten a flame by squeezing its rows.** Cutting it off leaves a square block.
- **Heap clouds:** circles alone look like bubbles. Bend the coordinates with two scales of noise, merge the circles' heights by smoothing, shade mostly by
  height above a flat base and only a little by slope. Draw in four greys and tint per world. Near clouds pass beside the subject, not over it.

## External

For motion the effects cannot make. Get the human's go-ahead with the cost first. Make the frames at the still's
size from the still (PixelLab `animate-with-text-v3` keeps the input as frame 1; `interpolation-v2` goes from
the still to an edited end frame; `edit-animation-v2` refines frames), save them as one horizontal sheet, and
add `{"effect": "external", "region": "<part>", "sheet": "<sheet>"}`. Use `map` to reorder or hold frames, with
`null` for frames that keep the still. Only the region is taken; it is snapped to the palette (an AI frame is
a new roll of the dice every time, so its own palette is never trusted). The usual gates follow. Alpha is hardened at 128; add
`"soft": "keep"` to take the sheet's alpha as it is (smoke, steam, a soft painted rim over clear sky), and give the
region `"alpha": true`.
