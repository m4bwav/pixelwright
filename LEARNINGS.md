# Learnings: pixelwright (formerly spritewright)

Procedural lessons for [README.md](README.md). Research findings live in [RESEARCH.md](RESEARCH.md); every change is logged in [CHANGELOG.md](CHANGELOG.md); test runs in [TESTS.md](TESTS.md); state in `evergreen.json`. Format and write-time gate: MAINTENANCE.md (LEARNINGS-FORMAT). Promoted and retired entries live in [LEARNINGS-ARCHIVE.md](LEARNINGS-ARCHIVE.md), each with its reason.

Write an entry the moment a real signal happens: a user correction, the same error twice, a discovered workaround, an environment fact, a stated preference, a failed test or a failure in use. Check existing entries first, by meaning (`evergreen.py search "<the lesson>" --kinds learnings` finds near-duplicates in every registered unit): add / update / retire / none. Trigger and Hypothesis are required. Promote after three confirmations; retire when harmful > helpful.

## Active

### L-102 · 2026-12-13 · Clean the cut figure's feet and leg gaps before rigging (`backdrop-left-at-the-feet`)
- Hypothesis: once `bg` and `holes` pass, the cut still is clean enough to rig.
- Rule: a background cut leaves backdrop in places the gates do not look at: the gap between the legs (enclosed, so the border flood never reaches it), haze and cast shadow under the feet and props, blood drips and shadow blobs on the floor, and 1-4 px see-through specks. A walk tears the leg gap into a strip and swings the floor bits with the feet as shards. Run `debris <cut> --bg-from <uncut> --fix` on every still before the rig and again on built frames (`--lying` for death and trip frames, where only pinholes are judged), and look at the feet at 4x. Cleaning moves the figure box, so keep hand-picked tables (hand boxes, arm lines) in still pixels, never fractions of the box; size limits for parts scale with height as well as width. Where a prop covers the legs (a mop across both shins), do not split the legs: sway the lower body as one piece.
- Evidence: play report on a sprite-NPC game mod 2026-12-13 (janitor's legs tore around a backdrop strip, priest had stray pixels and see-through specks at the shoes, patient's shoe shed a shard by an IV pole). Fix pass: 29 of 33 stills had leftovers; after it 0 of 33 stills and 0 frames flagged, `intact` passes 33 of 33, the limb gates found 2 box-relative tables that had slid 6-7 px and were moved to still pixels.
- Scope: skill (pixelwright, cutout rigs)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-13

### L-101 · 2026-12-12 · Cut the limb, not a rectangle around it (`clothing-swings-with-arm`)
- Hypothesis: an attack rig can swing every pixel right of the arm line, shoulder to hip, as "the arm".
- Rule: that rectangle also holds the coat panel, shirt edge or jacket hem beside the sleeve, so the swing drags clothing along and the animation looks cheap. Cut a sleeve-wide band (about 1.35 x the hand's width) from the hand straight up to the shoulder, pivot it at the band's top, leave everything outside it on the body, and fill the torso behind the arm with the lightest colour beside the cut (the next pixel is often outline, which smears a dark block). Find the hand on a chroma-filtered skin vote (a white hat or a blue gown wins a plain vote) and measure it on the blob's bottom rows (bare forearms join it); a bent arm holding a prop swings the forearm only. Gate the piece with `limbcut <still> <mask> --hand <box>` (slab, side, cross).
- Evidence: play report on a sprite-NPC game mod 2026-12-12 (a doctor's coat and a flannel jacket swinging with the arm). The rectangle cut failed 21 of 33 models on limbcut; the band cut 0 of 33, checked by eye on every peak frame; walks' `rigid` and `intact` still pass.
- Scope: skill (pixelwright-animate, cutout rigs)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-12

### L-100 · 2026-12-12 · A limb cut must not run through the part it moves (`limb-cut-through-hand`)
- Hypothesis: the front arm starts at a fixed fraction of the figure box (0.8) and ends at the hip line.
- Rule: a backpack, prop or hunched back widens the box, and the fixed line then runs through the hand: half the hand slides with the arm and half stays, so it stretches and shrinks every step. A hand hanging below the hip is also torn, its lower rows going to a leg. Measure the cut line from the part itself (the hand's back edge) and keep the whole part in one strip down to its lowest row. Gate with `rigid <still> <frames> --box <part>`: every row of the part must land at one offset. `intact` cannot see this, because the hue mass and the piece count do not change.
- Evidence: play report on a sprite-NPC game mod 2026-12-12 (a hand that pulsed while walking). The old walks tore the front arm on 20 of 33 models; after the measured line, 0 of 33. `rigid` fails the old walk and passes the new one.
- Scope: skill (pixelwright-animate, cutout rigs)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-12

### L-099 · 2026-12-12 · A cast shadow lies on the floor; every frame is one piece
- Hypothesis: background-hued dark pixels joined to the background through a 3 px channel are the cast shadow.
- Rule: dark clothing of the background's hue (cassock, black armour on lavender) can open to the background through a wide gap and pass that test. Only treat shade in the bottom band at the feet as shadow. Separately, gate every built animation frame with `islands --fix`. Specks the still carried (blood drops), and crumbs from rotation or shear, show as flickering loose pixels in play, even when `intact` passes the walk.
- Evidence: play screenshot of a sprite-NPC game mod 2026-12-12. The priest's lower cassock was see-through. After the band rule, `holes --source` flags the old cut (1033 leaked px) and the re-cut is whole. `islands` on 12,792 built frames dropped 988 specks and rejoined 20 pieces; only spawn-rise crops kept separate pieces.

### L-098 · 2026-12-12 · Cutout rigs: refill from the torso, never the original; never split a floor-length skirt
- Hypothesis: sliding a limb strip and keeping the original pixels in the gap avoids holes; every figure has two legs to split.
- Rule: a refill from the original leaves the moved limb's old outline as a ghost copy behind it. Fill vacated pixels from the torso column next to the cut. Gowns, robes and long aprons stay one piece (sway, whole-figure falls); pick them by eye, since a gap test is fooled by trains. `intact --ghost` catches the ghost on arm frames.
- Evidence: play screenshots of a sprite-NPC game mod 2026-12-12: a boss's arms showed a doubled outline in walk frames; a bride's gown split in two with a grey back half. Both fixed in the project's rig scripts; synthetic ghost flagged by `intact --ghost 0.15`, fixed frames pass.
- Scope: skill (pixelwright, references/transparent-assets.md)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-12

### L-097 · 2026-12-12 · A colour cut near the subject's colours bites see-through holes; pxw stays NumPy-only
- what: `bg --holes 20` at tol 40 on a grey-lavender ground erased grey-green skin and eye whites (the Pixel Horde ghost faces), and the border flood ate pale scalps that had no outline. Separately, the first `holes` build used scipy: it passed locally (scipy is installed there) and failed CI on all 6 runners.
- fix: an enclosed patch is cleared only if its mean distance is within tol/4; use tol 18 with `--shadow`; gate every cut with `holes --source`. Write pxw code with NumPy and Pillow only (`_flood`, `_grow`, `_parts`). Before pushing, grep the diff for new imports.
- source: C-20261212-24, PR #144.

### L-096 · 2026-11-21 · A silhouette gate on loops must skip frames whose alpha never changes
- Trigger: books round 7 (Blair p. 109): the run-cycle strobe check compares alpha masks of neighbouring frames;
  every glow or pulse loop on a building keeps one alpha, so an IoU-only test would flag them all.
- Rule: `cycle_same_silhouette` counts a pair only when the masks differ and still overlap above 0.97. Keep the
  same skip for any future mask-based motion check.

### L-095 · 2026-11-20 · A distance key leaves a key-tinted fringe; key by channel excess and clamp the spill
- Trigger: technique harvest of a web game's sprite pipeline (MIT): renders on green keep a 1 to 2 px blended
  edge that a colour-distance flood fill either leaves green or eats into the silhouette.
- Rule: for renders on a saturated key use `pxw.py bg --key`: alpha from min(key channels) - max(others), then
  drop the key channels by that excess on kept pixels. Binary for pixel art; `--ramp` only for painted art.
- Scope: skill (pixelwright-make)
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-11-20

### L-094 · 2026-11-19 · Sound frame: contact + 1 for hits, the flash frame for flash-led events
- Trigger: timing-and-gates said the sound lands on the flash frame; Williams (p. 294) puts a hard accent's sound
  one frame after contact, on the bounce. Both hold: the flash is often the bounce frame.
- Rule: gates.json states `contact_frame` and `sound_frame` separately and never forces them equal; the default
  (contact + 1) applies only when the brief names `contact_frame`, and a brief sets `sound_frame` for flash-led events.
- Scope: skill (pixelwright-animate)
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-11-19

### L-093 · 2026-11-19 · A light ramp step cannot keep a strong red's or blue's chroma
- Trigger: first `hue_ramp` builds of red and blue bases were chalky (top chroma 0.09 under 0.19) because sRGB
  holds little red or blue chroma near OKLab L 0.85, even leaning toward yellow.
- Rule: cap the peak chroma to what the top step can hold (top = 0.9 of peak), or lower `--top`; never let the
  gamut clip only the top step. Check any hand ramp with `pxw.py ramp --check`.

### L-092 · 2026-11-14 · Natural construction: never a rise or scan line; scaffold only where a builder would use one
- Trigger: five Place strips for odd shapes (field, stump, tower, open camp) were made with a home-made rise (the still revealed bottom-up behind a 2 px work front) instead of `assemble`'s natural site recipe. The owner read it as "futuristic construction with a laser line"; the redo then put a scaffold round a tree stump ("a stump is grown and then cut").
- Hypothesis: a reveal line is `buildup`'s sci-fi weld seam in disguise; and a scaffold is a builder's tool, so it only reads where a builder would climb.
- Rule: for a medieval or village building every placement strip is `pxw.py assemble` with `"vocabulary": "natural"`, adapting the plan to the shape (pit mode with `floor` and `props` for camps, fields and props) rather than writing a reveal. Scaffold (`walls` or `ring`) only on walled or tall buildings; fields, stumps, camps and fences get stakes, digging and parts set, no scaffold. A grown thing (stump, tree) stands from frame 0 and only what people add arrives. When a polygon cannot separate a part (sails over a cap, an axe in a stump), give the region a `maskImage`: for a looping still, the pixels that differ between its frames are the moving part.
- Evidence: a game project's PR redo (Blacksmith and Mill scaffolded; Camp Site, Farm, Firewood Station without), all five gates pass (last frame identical, 0 new colours, 0 outside silhouette).
- Scope: skill

### L-013 · 2026-10-23 · A spill whose source box equals its region reads as a flat tinted box
- Trigger: launchpad_stage_1 use: an amber `spill` per tower band (region and source both the band rect,
  strength 0.8) drew solid amber rectangles over the lattice.
- Hypothesis: inside the source box the spill is at full strength, so the whole region takes one tint with hard edges.
- Rule: keep a spill's source narrower than its region (the lamp column, not the band) and its strength near
  0.35 on large regions; zoom one frame at 3x before review.
- Evidence: a game project's anim-b5 launchpad_stage_1 use (strength 0.8 boxes, 0.35 glow, both pass the gate)
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-016 · 2026-10-23 · On soft-alpha painted art, a polygon part cuts the rim and `shift` leaves holes
- Trigger: Colony game FishingDock pilot: a polygon around the rowboat, `shift` [0, 1] with `behind: clear`,
  left water showing through along the gunwale (gates all passed, the zoom showed it).
- Hypothesis: the boat's soft top rim lay above the polygon edge; those pixels were never moved, so the cleared
  pixels below them had no source. The gates cannot see this: every changed pixel is inside an alpha region.
- Rule: on painted sprites with partial alpha, make a moving part's mask from the part's alpha connected
  component (flood fill alpha > 0 from inside the part, boxed away from neighbours), and make the shift zone
  that mask plus the travel. A flood fill can cross into a neighbour through soft pixels where they touch (L-019), so clip the mask at every contact and zoom a moved frame at 10x over a flat background before review.
- Evidence: the project's anim-work/pilot/FishingDock (boat-mask.png, boat-zone.png): clean edge, all gates pass
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-022 · 2026-10-23 · Cloth sway on a 48 px/tile painted building cannot reach the visibility bar
- Trigger: Colony game Weaver (the art lead approved "cloths sway from the rail"): `bend` at 2 px, then 3 px plus a
  loom creep, failed `noticeable` twice (peak 1.9% then 3.3% changed, focal 15 to 16 of 40).
- Hypothesis: four cloths of 20 to 60 pixels each, moving 1 to 3 px, change only their side edges; cloth is
  pale against pale straw and timber, so contrast is low too (L-021).
- Rule: a gentle cloth or plant sway is a secondary track, not a building's whole use animation. Pair it with a
  motion that has area or contrast, or ask the owner whether quiet is what they want; do not raise the amplitude
  past what cloth in a draught does.
- Evidence: the project's anim-work/pilot-r2/Weaver (gates.json, both runs); put to the art lead on the round 2 page
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-10-23

### L-027 · 2026-10-23 · Lift what is already painted before composing anything new
- Trigger: the art lead on the Quarry round 3: "instead of putting a new stone on top of the image, move the 4 stone blocks
  ... up and down, more slowly". Round 4's first fill (row-nearest) streaked the sand sideways into a flat olive
  slab, and in the one-block take pulled the old shadow in as a black blob.
- Hypothesis: on painted art an owner reads any added object as foreign however well it is shaded; a lift of the
  still's own pixels cannot be. Ground texture runs in every direction, so a sideways fill smears it, and its
  nearest neighbour may be a shadow.
- Rule: animate an object that is already in the still before composing a new one. For a lift, fill each vacated
  column by mirroring the ground just below the part, shade only that bare strip (0.8 to 0.9) and snap to the
  ground's own colours (saturated, not dark), never the full palette. Slow means holds: 32 f at 8 fps with a long
  rest and an eased lowering. Only if nothing in the still can move, compose a prop in contrasting tones with a
  shadow row and a cast shadow, no closed outline (L-021, L-024), and ask the owner if it sits near the bar.
  Fill: `behind: "grow"` (L-031), not the mirrored strip above.
- Evidence: the project's anim-work/pilot-r4/Quarry (both takes pass, focal 51 to 52)
- Scope: skill (amends L-021 and L-024 for painted art)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-028 · 2026-10-23 · A moved painted part must take its soft rim along, and the rim must not overwrite
- Trigger: the art lead on the Weaver round 3: "a little ghosting on the one to the left". The curtain's part mask only had
  pixels at alpha 200 or more, so its soft rim stayed put while the cloth swayed. With the rim included, its faint
  hem (alpha 1 to 86) replaced the opaque wall it moved onto and punched holes in it.
- Hypothesis: painted edges are a band of partial alpha; replacing pixels is right only for opaque ones, and behind
  a nearly see-through rim pixel there was air, not the neighbouring wall.
- Rule: grow the part into adjacent semi-transparent pixels; move it with `soft: "over"` (0.4.2) so rim pixels
  composite over what is under them; in the plate, clear the pixels behind rim pixels (alpha < 200) and fill only
  the opaque ones from their neighbours. Dump the alpha rows at the hem for both sway extremes.
- Evidence: the project's anim-work/pilot-r4/Weaver (f04 and f12 hem rows, gates pass);
  tests/test_pxw.py test_soft_over_keeps_a_wall_under_a_moved_soft_rim
- Scope: skill (part of plan hypothesis 7.1)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-029 · 2026-10-23 · Cloth travelling one way: move the light, not the pixels
- Trigger: the art lead on the Weaver round 3: the blue cloth should wrap around the loom and move over it, not back and
  forth. `scroll` would loop only if the cloth's texture repeated with the scroll period, and painted cloth does not.
- Hypothesis: the eye reads travel from lines moving across a surface; the surface's own shading can stay where it
  is.
- Rule: use `bands` (0.4.2): faint darker weave lines (gain -0.3, period 4, width 1.2) drifting along the cloth, one
  period per loop; give a second region (the drape) the same period and an `origin` so the lines carry over the
  edge. Pair it with a periodic part (the loom head lifting on each pick) for rhythm.
- Evidence: the project's anim-work/pilot-r4/Weaver (32 f, focal 17.8 against the quiet bar she accepted);
  tests/test_pxw.py test_bands_drift_along_dir_and_loop
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-10-23

### L-032 · 2026-10-23 · On fire that is already bright, a white coreTint snaps to a pale grey blotch
- Trigger: Colony game batch 1 Smelter, first draft: `brighten` at gain 1.2 with `coreTint` [1, 1, 1] on mouths that are
  already painted yellow-orange put a pale green-grey blotch at each hotspot.
- Hypothesis: the yellow pixels are near the top of the range, so whitening pushes them past every warm colour in the
  still and the palette lock picks the nearest pale colour it has, which is grey stone or plaster.
- Rule: when the fire is already bright in the still, keep the gain low (about 0.6) and the coreTint warm
  ([1, 0.85, 0.45]); the white core (Bakery, gain 1.5) is for fires painted dark or dull. Zoom on the peak frame
  before anyone sees it: the gates pass either way.
- Evidence: the project's anim-work/batch1/Smelter (make_b1.py smelter())
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-10-23

### L-033 · 2026-10-23 · brighten cannot light an opening painted near-black
- Trigger: Colony game batch 1 Brickworks: the kiln mouth is almost black with a few orange coal pixels; `brighten` failed
  `noticeable` at gain 1.2 and again at 2.5 with a warm coreTint.
- Hypothesis: brighten multiplies, so a near-black pixel stays near-black whatever the gain; only the few coal pixels
  move, too few for the share or focal bar.
- Rule: before briefing a glow, check the opening has painted mid-tones to multiply. A dark one needs new paint (a
  lit keyframe from an edit or inpaint, `external`, tweened) or a different motion; ask the human which.
- Evidence: the project's anim-work/batch1/Brickworks/frames.log
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-10-23

### L-078 · 2026-11-02 · Fill a dark opening by fading its rim inward, not by inventing a back wall
- Trigger: a cold furnace's flat black openings were filled with a painted interior (staggered brick courses, mortar,
  an ash floor). The reviewer said it looked like a bad painting of a wall stuck in the hole; what they wanted was the
  existing arch and jambs carried on into the dark.
- Hypothesis: at sprite scale a drawn back wall reads as a flat surface right behind the opening, so the hole loses its
  depth, and a regular pattern (courses, mortar) looks mechanical next to the painted stone. A gradient from the rim's
  own colours to near black reads as depth with no new detail to judge.
- Rule: for a dark opening (door, kiln or furnace mouth, window, cave), give each dark pixel the colour of the nearest
  rim pixel dimmed by its distance inside (a falloff over most of the opening's half-width, roughly 0.8 at 1 px down to
  under 0.1), a little darker under the top and a little lighter toward the floor, snapped to the still's palette. Add
  no pattern the painting did not already have. Below roughly 14 px across the fade draws puckered rings, so use a 1 px
  reveal in the rim's stone at about half brightness, then a flat dark back from the still's darkest stone, the
  bottom one or two rows slightly lighter as a floor (L-079).
- Evidence: a 96 px furnace with two arched mouths; the brick version was rejected, and the rim fade (10 px falloff)
  read as deep, dark mouths at 1x and 4x.
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-02

### L-085 · 2026-11-03 · A catch-all `rest` weld can crash assemble on an empty part
- Trigger: `pxw.py frames` raised IndexError in `_torch` on three buildings.
- Hypothesis: a final `rest` weld step had no pixels left because the other parts already covered the silhouette.
- Rule: drop the catch-all `rest` weld when the other parts cover the silhouette. `pxw.py assemble` reports these as `empty` with `ok: false`; a hand-written track gets the crash. Since 2026-11-05 `frames` draws no machine for an empty step.
- Evidence: all three passed with the empty step skipped; `uncovered_pixels` stayed 0. Reproduced on 0.9.1, 2026-11-05: a second weld step with no pixels left raises the IndexError at `_torch`.
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-05

### L-086 · 2026-11-05 · A rect rotate region turns whatever sits behind the wheel
- Trigger: a reviewer rejected a winch wheel because part of the fixed brace turned with it; every gate had passed.
- Hypothesis: `rotate` takes all pixels in its rects, and no gate can tell a wheel from the structure it overlaps.
- Rule: when a rotating part overlaps structure, drop the rotate track and spin a colour-and-radius mask taken from the still, leaving the rest on the plate; fill rim gaps by angle. Zoom into the part across the turn before review.
- Evidence: take 2 kept the brace fixed in a zoomed frame check; reviewer verdict pending.

### L-087 · 2026-11-06 · Soft-edged pixels show the ground when a piece moves onto a heap
- Trigger: a collapse heap kept green flecks after every hole enclosed by the silhouette had been filled, and the flecks survived a burnt recolour.
- Hypothesis: the source still has low-alpha edge pixels. They look solid on the plate, but moved onto other pieces they overwrite an opaque pixel with a see-through one.
- Rule: when a shard leaves its place, drop pixels under half alpha and make the rest opaque. Keep the untouched frame 0 as the still. To tell a colour from a hole, recolour the frame: a real colour changes, the ground does not.
- Evidence: flecks gone on five buildings after this change, checked on the rest frames at 2x; frame 0 still equals the still by script.
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-06

### L-088 · 2026-11-06 · Check a strip's last frame against the next strip's first frame
- Trigger: a clear strip ended on an empty plot while three of five construction strips it hands over to opened with a few hundred pixels already drawn, so the join would pop. Each strip passed its own gates.
- Hypothesis: gates look at one strip against its still. A sequence played one after another has joins no single strip's gate can see.
- Rule: when strips play in sequence, read the next strip's first frame and make the earlier strip end on it (`collapse --clear-to`). Compare what shows only: colour under alpha 0 is unseen and a byte compare fails on it.
- Evidence: opaque pixels on the first frame of the construction strips were 151, 165 and 338 on the three that popped and 0 on the other two.
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-06

### L-091 · 2026-11-12 · Overlays on finished art: the mask is the cost, not the shading
- Hypothesis: a roof-snow layer per building could be generated by script once the shading looked right.
- Rule: shading from the base pixel's luminance was solved in one pass; finding the roof was not. A colour mask works on thatch only; plank, shingle and slate need a hand polygon per sprite, animated strips need moving pixels removed, and every base-art redraw stales the mask. Estimate overlay work per sprite, wait for the base art to settle, and prefer an artist-painted roof mask. See skills/pixelwright-make/references/seasonal-overlays.md.
- Evidence: colony-sim roof-snow pilot, PRs 53/56/58/117 (about 35 sprites over 5 days); the owners parked it on 2026-11-12 as too cumbersome to iterate.
- Scope: skill (pixelwright-make)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-12

### L-090 · 2026-11-09 · Model-made effect animations: one grid, one palette, pinned, for all frames
- Hypothesis: per-frame snap and palette are enough to clean an image model's effect GIF.
- Rule: clean the whole animation at once (`pxw.py anim`): one grid offset and scale for every frame, one palette built from all frames, the key's spill removed and key-tinted greys neutralised, frames touching the ground pinned to one x. Soft "HD pixel art" has no detectable grid; take the art-pixel size from the user or a zoomed frame (`--scale 2.6`), never from run lengths (soft edges make them 1 px).
- Evidence: the explosion GIF from kasperzackgames/chatgpt-pixel-effects (316x301, 16 frames). Per-frame pxw snap found no grid (frames stayed 316x301, one collapsed to 4x4) and per-frame palettes gave 338 colours across the strip. `pxw.py anim --scale 2.6 --neutral-greys`: 122x115, 25 shared colours, mean wobble 0.96 -> 0.32 px (max 0.56), no magenta; the kit's own clean_gif.py (reproduced byte for byte): 122x116, 26 colours, 0.43 -> 0.30 (max 1.05). Fire pillar 23 colours, lightning on green 25.
- Scope: skill (pixelwright-animate)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-09

### L-089 · 2026-11-07 · Terrain tile variants: lock the borders, not the palette
- Hypothesis: a variant of an autotile (blob) sheet that must mix freely with the original needs matching edges, and a palette shift or snap breaks that.
- Rule: keep each tile's outer band (4 px at 48 px tiles) pixel-identical to the source and re-lay only the interior (offset copy of the full tile, ordered-dither fade into the band, never touching the outline's shading ring). Seamless by construction; check border equality per tile, not a seam heuristic. Seasonal recolours of the same sheet take the grass mask from the base sheet.
- Evidence: a colony-sim GrassOnSand sheet (2,121 colours, no fixed palette): V01 and its three season sheets pass border equality; a random 16x16 autotiled map mixing original and variant shows no seam.
- Scope: skill (pixelwright-make, tiles)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-07

## 2026-11-10 sleep loop from a death strip (colony-sim people sheets)
Chibi 32 px characters do not survive a 90 deg rotation to "lie down" (head is half the body; blankets read as crates). Cheapest convincing sleep: the pack's own prone (death) frame, middle half of the body columns shifted up 1 px on 2 of 4 frames, a 3x3 white z drifting up from the head end (taller end), skip the hit frame and scrub the blood colour. Now `pxw.py breathe` (0.14.0); reproduces the hand script's sleep rows pixel-for-pixel on all nine sheets.
- Scope: skill (pixelwright-animate)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-10

## 2026-11-18 natural site plans: eave must run parallel to the ridge
`pxw.py frames` natural site rafters join matching points on `eave` and `ridge`. When the eave slopes the other way from the ridge (Blacksmith PR 129: eave [[12,48],[74,52]], ridge [[20,28],[70,12]]) the rafters cross into a zig-zag the owner called "all jacked". Put the ridge on the still's top roof edge and the eave on the same slope, moved down by the roof's depth (Arvum batch34/measure.py does this automatically). Also: a roof region that misses part of the roof lets it show during the wall stage and pop in at the end; make the roof mask deep enough (batch35 DEPTH).
- Scope: skill (pixelwright-animate, site plans)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-18

## `tells-on-probation` (2026-12-02)
`pxw.py tells` (PR 91) failed its held-out test: hand-made mascot.png scored 1 tell, the AI pixel_2002_k8.png 0, and an independent rerun agreed. The owner kept it as report-only on probation: if it ever causes trouble (false alarms, confusion, a step relying on it) without helping, remove the command, its tests and its SKILL.md line. Never gate on it.
- Scope: skill (pixelwright-make, pxw.py tells)
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-02

## `bg-auto-refuses-white` (2026-12-04)
`pxw.py bg --key auto` refuses ComfyUI renders on a flat white background; `bg --colour fefefe --tol 12` keys them cleanly (636,428 px cleared on sprite_2002). The repo has no image fixtures, so held-out tests take ComfyUI output.
- Scope: skill (pixelwright, pxw.py bg)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-04

## `lying-pose-rests-on-floor` (2026-12-12)
A figure that lies down (face plant, corpse, knockdown) is drawn on an upright billboard whose bottom row sits on the floor. If a limb hangs below the body's resting line, the body floats above the floor and the limb seems to stab into it. Pixel Horde's trip face plant had the front arm at 20 degrees off straight down (arm 110 on whole -85); setting the arm's net angle to point along the body (arm 175) laid it flat. For lying frames, check that the lowest 10% of rows hold the widest run of the figure, not a single limb. Gap: `pxw.py intact` checks only whether a frame stays in one piece. A `rest` check (bottom rows have to cover most of the bbox width) would catch this. Not built yet.
- Scope: skill (pixelwright-animate, rigged poses)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-12

## `birefnet-v2-keeps-strands` (2026-12-17)
BiRefNet v2 (DIS5K, bf16, ComfyUI native `RemoveBackground` at 1024) against v1 on eight 1024 px images: two sprites composited over known alpha, three photos (fur, curly hair, a wine glass) and three illustrations. Sprites, edge-band alpha error v2 vs v1: 0.0103 vs 0.0448 on a flat lavender key, 0.0098 vs 0.0394 on a painted gradient (held out); pixels kept outside the figure 142 vs 502 and 61 vs 296. `bg --fringe 2 --holes 20 --tol 18 --shadow` on the flat key cut 9,578 subject pixels (grey shoes) and on the gradient kept 374,871 background pixels. Photos by eye on a checkerboard: v2 keeps flyaway hair and fur wisps that v1 smooths away, with a thin grey fringe on the kept strands; all three models leave the glass opaque. v2 runs at about 0.4 s warm and about 0.6 GB over idle vs 0.5 s and 2 GB for v1; the lite variant is 0.3 s but dropped part of a subject on two illustrations. Licence: Meta DINOv3 License, so v1 stays the default until the owner accepts it.
- Scope: skill (pixelwright, transparent-assets matting)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-17
