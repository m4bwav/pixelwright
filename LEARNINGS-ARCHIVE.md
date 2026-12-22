# Learnings archive: pixelwright

Promoted and retired entries from [LEARNINGS.md](LEARNINGS.md), each with the reason: promoted ones were folded into a main file (the parenthesis says where); retired ones were merged into another entry or their rule is now enforced in code (the Status line says which). Kept as the reasoning lineage so a retired rule is not re-added without cause, and so the IDs that the skills, CHANGELOG.md and TESTS.md cite still resolve. Paths in old entries such as `anim-work/` and `make_r3.py` belong to the projects the lessons came from, not to this repository; `tests/test_sw.py` is now `tests/test_pxw.py`.

## Consolidation 2026-12-21 (C-20261221-1)

Active entries were 27 of 25, plus six with no id that no count saw. Their rules now live in a command, a gate or a reference; each Status line says where. What ten of them share is L-110.

### L-102 · 2026-12-13 · Clean the cut figure's feet and leg gaps before rigging (`backdrop-left-at-the-feet`)
- Hypothesis: once `bg` and `holes` pass, the cut still is clean enough to rig.
- Rule: a background cut leaves backdrop in places the gates do not look at: the gap between the legs (enclosed, so the border flood never reaches it), haze and cast shadow under the feet and props, blood drips and shadow blobs on the floor, and 1-4 px see-through specks. A walk tears the leg gap into a strip and swings the floor bits with the feet as shards. Run `debris <cut> --bg-from <uncut> --fix` on every still before the rig and again on built frames (`--lying` for death and trip frames, where only pinholes are judged), and look at the feet at 4x. Cleaning moves the figure box, so keep hand-picked tables (hand boxes, arm lines) in still pixels, never fractions of the box; size limits for parts scale with height as well as width. Where a prop covers the legs (a mop across both shins), do not split the legs: sway the lower body as one piece.
- Evidence: play report on a sprite-NPC game mod 2026-12-13 (janitor's legs tore around a backdrop strip, priest had stray pixels and see-through specks at the shoes, patient's shoe shed a shard by an IV pole). Fix pass: 29 of 33 stills had leftovers; after it 0 of 33 stills and 0 frames flagged, `intact` passes 33 of 33, the limb gates found 2 box-relative tables that had slid 6-7 px and were moved to still pixels.
- Scope: skill (pixelwright, cutout rigs)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-13
- Status: promoted: C-20261221-1 · `pxw.py debris`; transparent-assets.md "Rigged frames"

### L-101 · 2026-12-12 · Cut the limb, not a rectangle around it (`clothing-swings-with-arm`)
- Hypothesis: an attack rig can swing every pixel right of the arm line, shoulder to hip, as "the arm".
- Rule: that rectangle also holds the coat panel, shirt edge or jacket hem beside the sleeve, so the swing drags clothing along and the animation looks cheap. Cut a sleeve-wide band (about 1.35 x the hand's width) from the hand straight up to the shoulder, pivot it at the band's top, leave everything outside it on the body, and fill the torso behind the arm with the lightest colour beside the cut (the next pixel is often outline, which smears a dark block). Find the hand on a chroma-filtered skin vote (a white hat or a blue gown wins a plain vote) and measure it on the blob's bottom rows (bare forearms join it); a bent arm holding a prop swings the forearm only. Gate the piece with `limbcut <still> <mask> --hand <box>` (slab, side, cross).
- Evidence: play report on a sprite-NPC game mod 2026-12-12 (a doctor's coat and a flannel jacket swinging with the arm). The rectangle cut failed 21 of 33 models on limbcut; the band cut 0 of 33, checked by eye on every peak frame; walks' `rigid` and `intact` still pass.
- Scope: skill (pixelwright-animate, cutout rigs)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-12
- Status: promoted: C-20261221-1 · `pxw.py limbcut`; transparent-assets.md "Rigged frames"

### L-100 · 2026-12-12 · A limb cut must not run through the part it moves (`limb-cut-through-hand`)
- Hypothesis: the front arm starts at a fixed fraction of the figure box (0.8) and ends at the hip line.
- Rule: a backpack, prop or hunched back widens the box, and the fixed line then runs through the hand: half the hand slides with the arm and half stays, so it stretches and shrinks every step. A hand hanging below the hip is also torn, its lower rows going to a leg. Measure the cut line from the part itself (the hand's back edge) and keep the whole part in one strip down to its lowest row. Gate with `rigid <still> <frames> --box <part>`: every row of the part must land at one offset. `intact` cannot see this, because the hue mass and the piece count do not change.
- Evidence: play report on a sprite-NPC game mod 2026-12-12 (a hand that pulsed while walking). The old walks tore the front arm on 20 of 33 models; after the measured line, 0 of 33. `rigid` fails the old walk and passes the new one.
- Scope: skill (pixelwright-animate, cutout rigs)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-12
- Status: promoted: C-20261221-1 · `pxw.py rigid`; transparent-assets.md "Rigged frames"

### L-099 · 2026-12-12 · A cast shadow lies on the floor; every frame is one piece
- Hypothesis: background-hued dark pixels joined to the background through a 3 px channel are the cast shadow.
- Rule: dark clothing of the background's hue (cassock, black armour on lavender) can open to the background through a wide gap and pass that test. Only treat shade in the bottom band at the feet as shadow. Separately, gate every built animation frame with `islands --fix`. Specks the still carried (blood drops), and crumbs from rotation or shear, show as flickering loose pixels in play, even when `intact` passes the walk.
- Evidence: play screenshot of a sprite-NPC game mod 2026-12-12. The priest's lower cassock was see-through. After the band rule, `holes --source` flags the old cut (1033 leaked px) and the re-cut is whole. `islands` on 12,792 built frames dropped 988 specks and rejoined 20 pieces; only spawn-rise crops kept separate pieces.
- Status: promoted: C-20261221-1 · `bg --shadow` keeps to the floor band (test_bg_shadow_keeps_dark_robe_above_the_feet), `pxw.py islands`; transparent-assets.md

### L-098 · 2026-12-12 · Cutout rigs: refill from the torso, never the original; never split a floor-length skirt
- Hypothesis: sliding a limb strip and keeping the original pixels in the gap avoids holes; every figure has two legs to split.
- Rule: a refill from the original leaves the moved limb's old outline as a ghost copy behind it. Fill vacated pixels from the torso column next to the cut. Gowns, robes and long aprons stay one piece (sway, whole-figure falls); pick them by eye, since a gap test is fooled by trains. `intact --ghost` catches the ghost on arm frames.
- Evidence: play screenshots of a sprite-NPC game mod 2026-12-12: a boss's arms showed a doubled outline in walk frames; a bride's gown split in two with a grey back half. Both fixed in the project's rig scripts; synthetic ghost flagged by `intact --ghost 0.15`, fixed frames pass.
- Scope: skill (pixelwright, references/transparent-assets.md)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-12
- Status: promoted: C-20261221-1 · `intact --ghost`; transparent-assets.md "Rigged frames" (ghost, split skirt)

### L-097 · 2026-12-12 · A colour cut near the subject's colours bites see-through holes; pxw stays NumPy-only
- what: `bg --holes 20` at tol 40 on a grey-lavender ground erased grey-green skin and eye whites (the Pixel Horde ghost faces), and the border flood ate pale scalps that had no outline. Separately, the first `holes` build used scipy: it passed locally (scipy is installed there) and failed CI on all 6 runners.
- fix: an enclosed patch is cleared only if its mean distance is within tol/4; use tol 18 with `--shadow`; gate every cut with `holes --source`. Write pxw code with NumPy and Pillow only (`_flood`, `_grow`, `_parts`). Before pushing, grep the diff for new imports.
- source: C-20261212-24, PR #144.
- Status: promoted: C-20261221-1 · transparent-assets.md section 3; NumPy and Pillow only is a rule in AGENTS.md, and CI runs without scipy

### L-096 · 2026-11-21 · A silhouette gate on loops must skip frames whose alpha never changes
- Trigger: books round 7 (Blair p. 109): the run-cycle strobe check compares alpha masks of neighbouring frames;
  every glow or pulse loop on a building keeps one alpha, so an IoU-only test would flag them all.
- Rule: `cycle_same_silhouette` counts a pair only when the masks differ and still overlap above 0.97. Keep the
  same skip for any future mask-based motion check.
- Status: promoted: C-20261221-1 · `cycle_same_silhouette` and its test, which includes a glow loop

### L-095 · 2026-11-20 · A distance key leaves a key-tinted fringe; key by channel excess and clamp the spill
- Trigger: technique harvest of a web game's sprite pipeline (MIT): renders on green keep a 1 to 2 px blended
  edge that a colour-distance flood fill either leaves green or eats into the silhouette.
- Rule: for renders on a saturated key use `pxw.py bg --key`: alpha from min(key channels) - max(others), then
  drop the key channels by that excess on kept pixels. Binary for pixel art; `--ramp` only for painted art.
- Scope: skill (pixelwright-make)
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-11-20
- Status: promoted: C-20261221-1 · `bg --key` with its tests

### L-094 · 2026-11-19 · Sound frame: contact + 1 for hits, the flash frame for flash-led events
- Trigger: timing-and-gates said the sound lands on the flash frame; Williams (p. 294) puts a hard accent's sound
  one frame after contact, on the bounce. Both hold: the flash is often the bounce frame.
- Rule: gates.json states `contact_frame` and `sound_frame` separately and never forces them equal; the default
  (contact + 1) applies only when the brief names `contact_frame`, and a brief sets `sound_frame` for flash-led events.
- Scope: skill (pixelwright-animate)
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-11-19
- Status: promoted: C-20261221-1 · `contact_frame` and `sound_frame` gates with their tests; timing-and-gates.md

### L-093 · 2026-11-19 · A light ramp step cannot keep a strong red's or blue's chroma
- Trigger: first `hue_ramp` builds of red and blue bases were chalky (top chroma 0.09 under 0.19) because sRGB
  holds little red or blue chroma near OKLab L 0.85, even leaning toward yellow.
- Rule: cap the peak chroma to what the top step can hold (top = 0.9 of peak), or lower `--top`; never let the
  gamut clip only the top step. Check any hand ramp with `pxw.py ramp --check`.
- Status: promoted: C-20261221-1 · `ramp --base` and `ramp --check` with their tests; recipe.md

### L-092 · 2026-11-14 · Natural construction: never a rise or scan line; scaffold only where a builder would use one
- Trigger: five Place strips for odd shapes (field, stump, tower, open camp) were made with a home-made rise (the still revealed bottom-up behind a 2 px work front) instead of `assemble`'s natural site recipe. The owner read it as "futuristic construction with a laser line"; the redo then put a scaffold round a tree stump ("a stump is grown and then cut").
- Hypothesis: a reveal line is `buildup`'s sci-fi weld seam in disguise; and a scaffold is a builder's tool, so it only reads where a builder would climb.
- Rule: for a medieval or village building every placement strip is `pxw.py assemble` with `"vocabulary": "natural"`, adapting the plan to the shape (pit mode with `floor` and `props` for camps, fields and props) rather than writing a reveal. Scaffold (`walls` or `ring`) only on walled or tall buildings; fields, stumps, camps and fences get stakes, digging and parts set, no scaffold. A grown thing (stump, tree) stands from frame 0 and only what people add arrives. When a polygon cannot separate a part (sails over a cap, an axe in a stump), give the region a `maskImage`: for a looping still, the pixels that differ between its frames are the moving part.
- Evidence: a game project's PR redo (Blacksmith and Mill scaffolded; Camp Site, Farm, Firewood Station without), all five gates pass (last frame identical, 0 new colours, 0 outside silhouette).
- Scope: skill
- Status: promoted: C-20261221-1 · effects.md "Natural construction" (odd shapes)

### L-013 · 2026-10-23 · A spill whose source box equals its region reads as a flat tinted box
- Trigger: launchpad_stage_1 use: an amber `spill` per tower band (region and source both the band rect,
  strength 0.8) drew solid amber rectangles over the lattice.
- Hypothesis: inside the source box the spill is at full strength, so the whole region takes one tint with hard edges.
- Rule: keep a spill's source narrower than its region (the lamp column, not the band) and its strength near
  0.35 on large regions; zoom one frame at 3x before review.
- Evidence: a game project's anim-b5 launchpad_stage_1 use (strength 0.8 boxes, 0.35 glow, both pass the gate)
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-10-23
- Status: promoted: C-20261221-1 · effects.md "Rules from use" (lights on at rest)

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
- Status: promoted: C-20261221-1 · effects.md "Rules from use" (soft edges)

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
- Status: promoted: C-20261221-1 · effects.md "Rules from use" (cloth and plants)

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
- Status: promoted: C-20261221-1 · effects.md "Rules from use" (what moves is already painted)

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
- Status: promoted: C-20261221-1 · `soft: over` with its test; effects.md "Rules from use" (soft edges)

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
- Status: promoted: C-20261221-1 · `bands` with its test; effects.md "Rules from use" (cloth and plants)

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
- Status: promoted: C-20261221-1 · effects.md "Rules from use" (painted fire)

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
- Status: promoted: C-20261221-1 · effects.md "Rules from use" (painted fire)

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
- Status: promoted: C-20261221-1 · effects.md "Rules from use" (dark openings)

### L-085 · 2026-11-03 · A catch-all `rest` weld can crash assemble on an empty part
- Trigger: `pxw.py frames` raised IndexError in `_torch` on three buildings.
- Hypothesis: a final `rest` weld step had no pixels left because the other parts already covered the silhouette.
- Rule: drop the catch-all `rest` weld when the other parts cover the silhouette. `pxw.py assemble` reports these as `empty` with `ok: false`; a hand-written track gets the crash. Since 2026-11-05 `frames` draws no machine for an empty step.
- Evidence: all three passed with the empty step skipped; `uncovered_pixels` stayed 0. Reproduced on 0.9.1, 2026-11-05: a second weld step with no pixels left raises the IndexError at `_torch`.
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-05
- Status: promoted: C-20261221-1 · `frames` draws no machine for an empty step and `assemble` reports it, both tested

### L-103 · 2026-11-05 · A rect rotate region turns whatever sits behind the wheel
- Trigger: a reviewer rejected a winch wheel because part of the fixed brace turned with it; every gate had passed.
- Hypothesis: `rotate` takes all pixels in its rects, and no gate can tell a wheel from the structure it overlaps.
- Rule: when a rotating part overlaps structure, drop the rotate track and spin a colour-and-radius mask taken from the still, leaving the rest on the plate; fill rim gaps by angle. Zoom into the part across the turn before review.
- Evidence: take 2 kept the brace fixed in a zoomed frame check; reviewer verdict pending.
- Note: written as a second L-086 (that id was taken on 2026-11-04); renumbered 2026-12-21.
- Status: promoted: C-20261221-1 · effects.md "Rules from use" (parts set into a building)

### L-087 · 2026-11-06 · Soft-edged pixels show the ground when a piece moves onto a heap
- Trigger: a collapse heap kept green flecks after every hole enclosed by the silhouette had been filled, and the flecks survived a burnt recolour.
- Hypothesis: the source still has low-alpha edge pixels. They look solid on the plate, but moved onto other pieces they overwrite an opaque pixel with a see-through one.
- Rule: when a shard leaves its place, drop pixels under half alpha and make the rest opaque. Keep the untouched frame 0 as the still. To tell a colour from a hole, recolour the frame: a real colour changes, the ground does not.
- Evidence: flecks gone on five buildings after this change, checked on the rest frames at 2x; frame 0 still equals the still by script.
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-06
- Status: promoted: C-20261221-1 · `pxw.py collapse` drops pixels under half alpha when it draws a shard

### L-088 · 2026-11-06 · Check a strip's last frame against the next strip's first frame
- Trigger: a clear strip ended on an empty plot while three of five construction strips it hands over to opened with a few hundred pixels already drawn, so the join would pop. Each strip passed its own gates.
- Hypothesis: gates look at one strip against its still. A sequence played one after another has joins no single strip's gate can see.
- Rule: when strips play in sequence, read the next strip's first frame and make the earlier strip end on it (`collapse --clear-to`). Compare what shows only: colour under alpha 0 is unseen and a byte compare fails on it.
- Evidence: opaque pixels on the first frame of the construction strips were 151, 165 and 338 on the three that popped and 0 on the other two.
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-06
- Status: promoted: C-20261221-1 · `collapse --clear-to` with its test; pixelwright-animate SKILL.md

### L-091 · 2026-11-12 · Overlays on finished art: the mask is the cost, not the shading
- Hypothesis: a roof-snow layer per building could be generated by script once the shading looked right.
- Rule: shading from the base pixel's luminance was solved in one pass; finding the roof was not. A colour mask works on thatch only; plank, shingle and slate need a hand polygon per sprite, animated strips need moving pixels removed, and every base-art redraw stales the mask. Estimate overlay work per sprite, wait for the base art to settle, and prefer an artist-painted roof mask. See skills/pixelwright-make/references/seasonal-overlays.md.
- Evidence: colony-sim roof-snow pilot, PRs 53/56/58/117 (about 35 sprites over 5 days); the owners parked it on 2026-11-12 as too cumbersome to iterate.
- Scope: skill (pixelwright-make)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-12
- Status: promoted: C-20261221-1 · seasonal-overlays.md

### L-090 · 2026-11-09 · Model-made effect animations: one grid, one palette, pinned, for all frames
- Hypothesis: per-frame snap and palette are enough to clean an image model's effect GIF.
- Rule: clean the whole animation at once (`pxw.py anim`): one grid offset and scale for every frame, one palette built from all frames, the key's spill removed and key-tinted greys neutralised, frames touching the ground pinned to one x. Soft "HD pixel art" has no detectable grid; take the art-pixel size from the user or a zoomed frame (`--scale 2.6`), never from run lengths (soft edges make them 1 px).
- Evidence: the explosion GIF from kasperzackgames/chatgpt-pixel-effects (316x301, 16 frames). Per-frame pxw snap found no grid (frames stayed 316x301, one collapsed to 4x4) and per-frame palettes gave 338 colours across the strip. `pxw.py anim --scale 2.6 --neutral-greys`: 122x115, 25 shared colours, mean wobble 0.96 -> 0.32 px (max 0.56), no magenta; the kit's own clean_gif.py (reproduced byte for byte): 122x116, 26 colours, 0.43 -> 0.30 (max 1.05). Fire pillar 23 colours, lightning on green 25.
- Scope: skill (pixelwright-animate)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-09
- Status: promoted: C-20261221-1 · `pxw.py anim`; model-effects.md

### L-089 · 2026-11-07 · Terrain tile variants: lock the borders, not the palette
- Hypothesis: a variant of an autotile (blob) sheet that must mix freely with the original needs matching edges, and a palette shift or snap breaks that.
- Rule: keep each tile's outer band (4 px at 48 px tiles) pixel-identical to the source and re-lay only the interior (offset copy of the full tile, ordered-dither fade into the band, never touching the outline's shading ring). Seamless by construction; check border equality per tile, not a seam heuristic. Seasonal recolours of the same sheet take the grass mask from the base sheet.
- Evidence: a colony-sim GrassOnSand sheet (2,121 colours, no fixed palette): V01 and its three season sheets pass border equality; a random 16x16 autotiled map mixing original and variant shows no seam.
- Scope: skill (pixelwright-make, tiles)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-07
- Status: promoted: C-20261221-1 · recipe.md (tile)

### L-104 · 2026-11-10 · Sleep loop from a death strip (colony-sim people sheets)
Chibi 32 px characters do not survive a 90 deg rotation to "lie down" (head is half the body; blankets read as crates). Cheapest convincing sleep: the pack's own prone (death) frame, middle half of the body columns shifted up 1 px on 2 of 4 frames, a 3x3 white z drifting up from the head end (taller end), skip the hit frame and scrub the blood colour. Now `pxw.py breathe` (0.14.0); reproduces the hand script's sleep rows pixel-for-pixel on all nine sheets.
- Scope: skill (pixelwright-animate)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-10
- Status: promoted: C-20261221-1 · `pxw.py breathe` with its test; pixelwright-animate SKILL.md

### L-105 · 2026-11-18 · Natural site plans: the eave must run parallel to the ridge
`pxw.py frames` natural site rafters join matching points on `eave` and `ridge`. When the eave slopes the other way from the ridge (eave [[12,48],[74,52]], ridge [[20,28],[70,12]]) the rafters cross into a zig-zag the owner called "all jacked". Put the ridge on the still's top roof edge and the eave on the same slope, moved down by the roof's depth (the project's measuring script does this). Also: a roof region that misses part of the roof lets it show during the wall stage and pop in at the end; make the roof mask deep enough.
- Scope: skill (pixelwright-animate, site plans)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-11-18
- Status: promoted: C-20261221-1 · effects.md "Natural construction" (eave and ridge)

### L-107 · 2026-12-04 · `bg-auto-refuses-white`
`pxw.py bg --key auto` refuses ComfyUI renders on a flat white background; `bg --colour fefefe --tol 12` keys them cleanly (636,428 px cleared on sprite_2002). The repo has no image fixtures, so held-out tests take ComfyUI output.
- Scope: skill (pixelwright, pxw.py bg)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-04
- Status: promoted: C-20261221-1 · transparent-assets.md section 2

### L-108 · 2026-12-12 · `lying-pose-rests-on-floor`
A figure that lies down (face plant, corpse, knockdown) is drawn on an upright billboard whose bottom row sits on the floor. If a limb hangs below the body's resting line, the body floats above the floor and the limb seems to stab into it. Pixel Horde's trip face plant had the front arm at 20 degrees off straight down (arm 110 on whole -85); setting the arm's net angle to point along the body (arm 175) laid it flat. For lying frames, check that the lowest 10% of rows hold the widest run of the figure, not a single limb. Gap: `pxw.py intact` checks only whether a frame stays in one piece. A `rest` check (bottom rows have to cover most of the bbox width) would catch this. Not built yet.
- Scope: skill (pixelwright-animate, rigged poses)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-12
- Status: promoted: C-20261221-1 · transparent-assets.md "Rigged frames"; the missing `rest` gate is noted in L-110

### L-109 · 2026-12-17 · `birefnet-v2-keeps-strands`
BiRefNet v2 (DIS5K, bf16, ComfyUI native `RemoveBackground` at 1024) against v1 on eight 1024 px images: two sprites composited over known alpha, three photos (fur, curly hair, a wine glass) and three illustrations. Sprites, edge-band alpha error v2 vs v1: 0.0103 vs 0.0448 on a flat lavender key, 0.0098 vs 0.0394 on a painted gradient (held out); pixels kept outside the figure 142 vs 502 and 61 vs 296. `bg --fringe 2 --holes 20 --tol 18 --shadow` on the flat key cut 9,578 subject pixels (grey shoes) and on the gradient kept 374,871 background pixels. Photos by eye on a checkerboard: v2 keeps flyaway hair and fur wisps that v1 smooths away, with a thin grey fringe on the kept strands; all three models leave the glass opaque. v2 runs at about 0.4 s warm and about 0.6 GB over idle vs 0.5 s and 2 GB for v1; the lite variant is 0.3 s but dropped part of a subject on two illustrations. Licence: Meta DINOv3 License, so v1 stays the default until the owner accepts it.
- Scope: skill (pixelwright, transparent-assets matting)
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-17
- Status: promoted: C-20261221-1 · transparent-assets.md section 3

## Retired

### L-017 · 2026-10-23 · `pulse` on a painted flame flattens it past strength about 0.4
- Trigger: Colony game Bakery pilot: fire `pulse` toward [255, 236, 170] at strength 0.7 turned the flame a
  flat pale peach at the peak frame and lost its yellow core.
- Hypothesis: pulse lerps every pixel toward one colour, so at high strength all pixels converge and the painted
  variation that makes it read as fire disappears; snapping to the warm ramp then picks the same few colours.
- Rule: on painted art keep `pulse` strength at or under 0.4 with `hot` near the flame's own brightest colour
  (Bakery: [255, 214, 110]); carry visibility with a second weak track on the surface around it. A brightness
  curve that keeps relative variation (multiply, not lerp) is the real fix: plan section 7.3.
- Evidence: the project's anim-work/pilot/Bakery/zoom.png (texture kept, all gates pass, peak share 9.8%)
- Scope: skill (fixed in 0.4.0: `brighten`, see L-020)
- Status: retired: 2026-11-05 · superseded: the 0.4 cap on `pulse` was a workaround until `brighten` (L-020, L-023) · helpful 2 · harmful 0 · last_confirmed 2026-10-23

### L-019 · 2026-10-23 · An alpha-component mask picks up a neighbour's soft edge where they touch
- Trigger: the art lead on the FishingDock pilot: "a little bit of the dock comes off in the animation". The boat's
  alpha component (L-016) had joined the dock through three semi-transparent edge pixels at the bow.
- Hypothesis: soft edges of two painted objects overlap by a pixel or two, so a flood fill crosses between them;
  the gates cannot see it because every changed pixel is inside the mask.
- Rule: after building a part mask from an alpha component, zoom the places where the part touches another object
  and clip the mask there (FishingDock: x < 38). Check the moved frame at 10x over a flat colour at every contact.
- Evidence: the project's anim-work/pilot-r2/FishingDock (dock corner intact in all 16 frames, gates pass)
- Scope: skill
- Status: retired: 2026-11-05 · merged into L-016 · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-020 · 2026-10-23 · Painted fire reads as glowing when its own colours are multiplied, not lerped
- Trigger: the art lead on the Bakery pilot: "we want the action to be more visible. Intensify the inside of the oven".
  The round 1 `pulse` was capped at 0.4 to keep texture (L-017), so it stayed faint.
- Hypothesis: multiplying each pixel (red most, blue least) lifts the whole oven toward yellow-orange while
  keeping the darker strokes darker, so texture survives at a strength `pulse` cannot reach.
- Rule: for fire or lamps in painted art use `brighten` (gain about 0.9, tint [1, 0.75, 0.4]) on the whole
  interior, masked by hue (red > blue + 30) inside an ellipse, plus a weak `brighten` on the rim; not `pulse`.
- Evidence: the project's anim-work/pilot-r2/Bakery (peak focal change 44.2, all gates pass, zoom shows strokes)
- Scope: skill
- Status: retired: 2026-11-05 · merged into L-023: the even multiply it recommended was rejected for having no light source · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-021 · 2026-10-23 · A small moving prop is seen by contrast with what is behind it, not by size
- Trigger: Colony game Quarry round 2 (the art lead: raise and lower the load of stones). A load cut from grey rim
  stones over the grey pit wall failed `noticeable` (focal 34.6) and was hard to see in the zoom.
- Hypothesis: the focal brightness gate and the eye both measure contrast; same-tone pixels moving over same-tone
  pixels change almost nothing.
- Rule: build a hauled or carried prop from the still's pixels of a tone that contrasts with its path (pale cut
  blocks over the dark wall) and give it a 1 px outline in a dark colour from the still (the rope). Compose it as
  an `external` sheet with its rope (L-015).
- Evidence: the project's anim-work/pilot-r2/Quarry/make_quarry.py (pale sling: focal 43.9, passes)
- Scope: skill
- Status: retired: 2026-11-05 · merged into L-027: its outline was rejected on painted art, and lifting painted pixels replaced the added prop · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-024 · 2026-10-23 · An outline around a moved prop reads as a sticker on painted art
- Trigger: the art lead on the Quarry round 2: "the square border around the stone looks silly and doesn't appear in the
  same style". The 1 px dark rope outline (L-021) was what made the load pass `noticeable`.
- Hypothesis: painted objects in her art are bounded by tone changes and soft shadow, never by a line; a closed
  outline is a pixel-art convention. Without it, a pale prop over pale ground loses most of its contrast.
- Rule: on painted art give a moving prop an irregular silhouette, a shadow row on its underside chosen from the
  still's darker tones of the same material, and a cast shadow on the ground beneath it (the ground's own pixels
  darkened, growing as it nears the ground); no outline. Expect it to sit near the visibility bar and ask the owner
  rather than adding the outline back.
- Evidence: the project's anim-work/pilot-r3/Quarry/make_quarry.py (focal 33.4 without, 36.3 with the cast shadow;
  fails twice, put to the art lead on the round 3 page)
- Scope: skill (amends L-021 for painted art)
- Status: retired: 2026-11-05 · merged into L-027 · helpful 0 · harmful 0 · last_confirmed 2026-10-23

### L-025 · 2026-10-23 · Two review servers can share one port on Windows, and the human sees the older page
- Trigger: stopping the round 2 page on 8766 found two `sw.py review` processes listening there (round 1's page
  had never stopped). Either could have answered the art lead's clicks.
- Hypothesis: `http.server` sets `allow_reuse_address`, and on Windows SO_REUSEADDR lets a second socket bind a
  port that is already listening, with no error.
- Rule: `review` binds exclusively (fixed in 0.4.1) and fails when the port is taken. Before serving a new round,
  list listeners on the port and check each one's command line; stop old rounds by PID.
- Evidence: netstat on 127.0.0.1:8766 (PIDs 81468 pilot-review, 88008 pilot-r2); tests/test_sw.py
  test_review_refuses_a_busy_port
- Scope: skill
- Status: retired: 2026-11-05 · fixed in code: `review` binds exclusively and fails on a busy port (test_review_refuses_a_busy_port), so the trigger cannot recur · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-026 · 2026-10-23 · A fire's glow must stop short of the oven mouth's rim
- Trigger: the art lead on the Bakery round 3: "the fire highlights on the edge are a little too bright for the edge of the
  stove". An ellipse mask took in the pale stone sill, and the hotspot (radius 10, floor 0.25) lit the fire pixels at
  the mouth by +130 to +170.
- Hypothesis: real oven light is strongest at the back and the mouth's rim stays near its painted tone; an ellipse
  catches stone, and a long falloff carries core-strength light to the edge.
- Rule: mask a fire by what it is (saturated pixels plus the dark inner walls) inside the ellipse; split off a 2 px
  edge ring at low gain (0.25); set the hotspot radius to about the distance from the back to the mouth minus 2,
  with floor 0.15; keep the outer stone lip at gain 0.12 or less. Check the peak frame per pixel at the rim.
- Evidence: the project's anim-work/pilot-r4/make_r4.py bakery() (focal 40.5, all gates pass, rim near still tone)
- Scope: skill (amends L-023)
- Status: retired: 2026-11-05 · merged into L-023 · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-035 · 2026-10-23 · Puffs sampled from a plume's soft edge come out as rings
- Trigger: Colony game batch 1 round 2 Smoking Hut, first rise take: puff discs sampled from the plume's upper curl read
  as faint "C" shaped rings, not puffs; gates passed.
- Hypothesis: the curl's edge pixels are mostly see-through, so a disc mapped onto it is dense in a ring and empty in
  the middle wherever the curl was thin.
- Rule: take the puff texture from the plume's densest opaque paint (here the column over the chimney mouth) and
  multiply its own alpha by the life and edge fall-off; zoom on a frame row before the page.
- Evidence: the project's anim-work/batch1-r2/make_r2.py puff_layer()
- Scope: skill
- Status: retired: 2026-11-05 · merged into L-036 · helpful 0 · harmful 0 · last_confirmed 2026-10-23

### L-045 · 2026-10-24 · Downscaling the touched area can move a pixel just outside it; pin the outside to frame 0
- Trigger: the Sawmill L1 loop on the picked seed failed "outside unchanged": one pixel at (60, 48), 1 level of 255,
  in 4 of 16 frames.
- Hypothesis: the hi-res frame is composited only inside the dilated part area, but the downscale to canvas size
  blends a few hi-res pixels across that boundary, so rounding can flip a neighbour by a level.
- Rule: after downscaling, copy frame 0 into every frame outside the part's union area and report the largest drift
  that was pinned; a drift of more than a couple of levels means the area is too tight, not a rounding flip.
- Evidence: wheel_loop.py `outside_drift_pinned` [0,0,1,0,0,0,0,1,1,0,0,0,0,1,0,0]. sw.py `model_rotate` composites
  the same way and may need the same pin (not yet seen there).
- Scope: skill
- Status: retired: 2026-11-05 · scope gone: the drift came from a project's own wheel_loop.py; `model_rotate` writes only pixels that differ from the downscaled frame 0, inside its region, and `changed_outside_mask` gates the rest · helpful 1 · harmful 0 · last_confirmed 2026-10-24

### L-046 · 2026-10-24 · A count-median cut spends a palette on near-black twins in a real render
- Trigger: `pxw.py make` on a real Z-Image "pixel art" potion with `{"colours": 12}` gave #020202, #030302 and
  #030303 as three palette entries (artwright: 4 near-duplicate pairs) and lost the cork's brown to pink.
- Hypothesis: the outline is the most common colour; splitting a box at the median by count keeps halving that
  flat, slightly noisy black area, so small but distinct colours (the cork) never get a box.
- Rule: split at the widest channel's mean value, then merge colours closer than 0.03 in OKLab (the more common
  one stays). A palette can come out with fewer than N colours; that is right, not a bug.
- Evidence: after the change the same render gives 8 distinct colours, the brown cork back, artwright
  `clean_pixel_art` true with 0 near-duplicate pairs; tests/test_make.py `test_median_cut_spends_no_colours_on_twins`.
- Scope: skill
- Status: retired: 2026-11-05 · fixed in code: median cut splits at the mean and merges twins (test_median_cut_spends_no_colours_on_twins) · helpful 1 · harmful 0 · last_confirmed 2026-10-24

### L-047 · 2026-10-24 · aw.py pixel nests its verdict under items; a gate reading a missing key passes silently
- Trigger: the first real make printed `ok: true` with the whole aw.py output under `aw_pixel`; the gate test
  `.get("clean_pixel_art") is not False` was reading None.
- Hypothesis: `aw.py pixel` returns `{"items": [{... "clean_pixel_art": ...}], "ok": ...}`; an "is not False" test
  turns any missing key into a pass.
- Rule: read `items[0]` from aw.py, and test a gate against an explicit failing stub (`PIXELWRIGHT_AW` pointing at
  a script that prints a "not clean" verdict) so a shape change fails loudly.
- Evidence: tests/test_make.py `test_artwright_verdict_fails_the_make`; the real potion run before and after.
- Scope: skill
- Status: retired: 2026-11-05 · fixed in code: the make gate reads `items[0]` (test_artwright_verdict_fails_the_make); AGENTS.md already requires tests that fail when the behaviour breaks · helpful 1 · harmful 0 · last_confirmed 2026-10-24

### L-048 · 2026-10-24 · artwright judged a small native sprite on a false grid and failed a pixel-perfect make
- Trigger: the action-make-1 A/B runs: `pxw.py make` recovered the 16x16 potion exactly (10x16 after crop), yet
  `aw_pixel` said not clean: scale 7, alignment 26.7%, 0% uniform blocks, 7.03% transitional pixels. Two runs then
  tried to write this lesson into the plugin's own LEARNINGS.md and were refused.
- Hypothesis: a sprite this small has too few edges for aw's grid search, and at native scale every one-pixel
  shading step between two flat colours counts as a blend.
- Rule: make output is native, so the make gate calls `aw.py pixel --scale 1`; artwright 0.4.1 reports the
  transitional share at a stated scale of 1 instead of failing it (artwright L-012). With an older artwright the
  blend problem remains: check the pixels and say so, never loosen the budget.
- Evidence: C-20261024-2; tests/test_make.py `test_artwright_is_told_the_output_is_native`; the eval potion passes
  with both fixes and fails with either alone.
- Status: retired: 2026-11-05 · fixed in code: the make gate passes `--scale 1` (test_artwright_is_told_the_output_is_native) · helpful 1 · harmful 0 · last_confirmed 2026-10-24

### L-068 · 2026-10-30 · A round scaffold hides the build and reads as real scaffolding
- Trigger: the game's owner asked for a circular scaffold that goes up before anything else, so the construction is
  mostly hidden behind it.
- Hypothesis: a ring of thick poles with ledgers and front boarding, standing on the ground and taken down tier by
  tier, reads as scaffolding at 1x (not as chatter), and hiding the build behind it spares the frame-by-frame order
  most of its scrutiny.
- Rule: use `scaffold: "ring"`; keep poles a bay of about 16 px apart and the ring at 1.05 of the diamond, fitted to
  the canvas. The first try (ring at 1.15, a pole every 9 px) ran off both canvas edges and read as a woven basket.
- Evidence: on a 3x3 thatched house and an open brick shed (96 px), every gate passed with the scaffold's pixels
  exempt, 0 new colours, last frame identical; the 3x contact row read as a scaffold after the spacing change.
- Scope: skill
- Status: retired: 2026-11-05 · merged into L-069: its spacing and ring size were replaced by the defaults L-069 records; `ring` is for round sites only · helpful 1 · harmful 0 · last_confirmed 2026-10-30

### L-079 · 2026-11-02 · On a small dark opening, skip the radial fade
- Trigger: the L-078 rim fade on a furnace mouth about 12 px wide was rejected as puckered: the depth steps drew
  concentric rings that pinched toward the centre. The larger mouth beside it, same method, was liked.
- Hypothesis: on a small hole every fade step is a visible one-pixel ring, so the gradient reads as a shape of its own
  instead of depth.
- Rule: below roughly 14 px across, use a 1 px reveal in the rim's stone at about half brightness, then a flat dark
  back from the still's darkest stone, the bottom one or two rows slightly lighter as a floor. Keep L-078 for larger
  openings.
- Evidence: a 96 px furnace; the small arch re-made this way read as a plain stone opening at 1x and 6x.
- Scope: skill
- Status: retired: 2026-11-05 · merged into L-078 · helpful 1 · harmful 0 · last_confirmed 2026-11-02

## Promoted

### L-001 · 2026-10-23 · A colour selector alone lights the wrong parts; box it in first
- Trigger: a "warm pixels" rule on a foundry lit its hazard stripes along with the furnace.
- Hypothesis: stripes, rust and lamps share hues; hue alone cannot tell a lamp from paint.
- Rule: every glowing region is a rectangle or polygon around the lit part, narrowed with `select`; never a
  selector over the whole sprite.
- Evidence: pilot foundry brief; `sw.py mask` output read before frames
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 1, `select` inside a box) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-002 · 2026-10-23 · Light is additive; a tint toward a colour turns metal to mud
- Trigger: the first furnace spill blended the metal toward orange and read as a tan smear.
- Hypothesis: real cast light brightens and warms a lit surface; blending toward a flat colour flattens shading.
- Rule: `spill` adds `tint * strength * falloff` to the existing colour, then snaps; do not blend toward a target.
- Evidence: pilot foundry use sheet, before and after
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md table, `spill` is additive) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-003 · 2026-10-23 · Per-pixel random dust reads as TV static
- Trigger: the first placement dust was independent random pixels per frame.
- Hypothesis: the eye reads uncorrelated per-pixel noise as signal noise, not a cloud.
- Rule: particle clouds come from a coarse random grid smoothly upscaled and drifted between frames (`dust`),
  or from a few tracked puffs (`puffs`); never fresh per-pixel noise each frame.
- Evidence: pilot foundry and small_factory place sheets
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md, Rules from use) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-004 · 2026-10-23 · Motion has to be bigger than feels right to read at game zoom
- Trigger: a 9 degree arm dip was invisible at 3x; 13 degrees read.
- Hypothesis: at 1x to 3x a part move of under 2 px at its tip is lost in the still's detail.
- Rule: size moves so the part's far end travels at least 2 to 3 px; check the 4x preview and the gate's
  `noticeable` before review.
- Evidence: pilot small_factory use sheet
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md, Rules from use) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-005 · 2026-10-23 · Pick particle sources with sky above them inside the frame
- Trigger: a chimney touched the top edge (y = 0), so smoke could not rise inside the 128 px frame.
- Hypothesis: sheets keep the still's frame size; anything above the top edge is cut.
- Rule: before choosing a smoke or spark source, check the grid for at least 8 px of transparent sky above it;
  otherwise use another vent.
- Evidence: pilot small_factory (steam from the left tank vent instead)
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md, Rules from use) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-006 · 2026-10-23 · Palette snap flattens a pulse into two or three flat steps
- Trigger: a 10-frame furnace flare with only the still's oranges plus two hot colours came out as 3 visible
  levels (peak held 4 frames, settle in one jump) and never reached white at default `strength` 0.8.
- Hypothesis: `pulse` output snaps to the region ramp, so the curve has only as many visible steps as the ramp
  has colours between rest and hot.
- Rule: for a flare, set `strength` 1.0 and put 3 to 4 graded hot colours in `extraColours` (rest orange to
  near-white); read `focal_mean_abs_luma_delta` for distinct steps before review.
- Evidence: eval fixture machine.png use sheet, before and after (written by an A/B run, T-20261023-2)
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md, Rules from use) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-007 · 2026-10-23 · Construction must look like a real site, not a hologram
- Trigger: Mark redid both `buildup` place sheets: "the general effect is cool, but I'm looking more hard scifi,
  more like it gets unfolded and erected"; then "closer to real life with drone, cranes and trollies putting
  everything into place, some parts might unfold from others ... some parts prepared beforehand in a factory and
  others built on site".
- Hypothesis: a glowing seam with a dotted outline reads as sci-fi fabrication; a hard sci-fi colony wants
  believable logistics: prefab modules delivered and set down, parts telescoping and unfolding, welding on site.
- Rule: make placement construction with `assemble` (crane, drone, trolley, telescope, hinge, weld). Not `buildup`.
  Draw machines (cable, spreader bar, drones) light enough to read against a dark sky (cable grey 124, not black).
- Evidence: a game project's foundry and small_factory place sheets, 2026-10-23
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2, `assemble` over `buildup`) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-008 · 2026-10-23 · A power-on dust track held at full strength reads as a hard fog stripe during construction
- Trigger: Mark redid 4 place sheets: "the fog gets layered on in the beginning like a sharp rectangle and then it
  disperses at the end ... fog could form from the drones flying around, but not as a sharp square that's left to
  right applied"; "the initial stripe at the bottom ... too exactly even".
- Hypothesis: `sw.py assemble` 0.2.0 prefixed every track's curve with its first value, so the "dust settles" track
  stood at full strength from frame 0, and the full-width pad weld swept that haze in as a rectangle in 3 frames.
- Rule: dust in construction comes from the machines (0.3.0: puffs at trolley wheels, the welding torch near the
  ground, drone downwash, touchdowns), the haze ramps up from 0 and is lumpy; split a pad into 2 or 3 plates.
  Machines drawn moving need easing and trails (Mark: "more organic", "give other drones trails").
- Evidence: a game project's anim-b1 picks (crusher, construction_yard, small_factory, foundry place), re-made in anim-b2
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md Patterns, deck plates; dust from machines is `assemble` code) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-009 · 2026-10-23 · Machines drawn over a building vanish in the building's own colours
- Trigger: a work drone and a cart over construction_yard's still could not be found even at 6x zoom.
- Hypothesis: MACHINE greys and the accent yellow are the colours these buildings are made of.
- Rule: in a use animation, give a `drone` or `cart` over the building a `machine` livery the still does not use
  (cyan worked), and zoom one frame to check it reads before review.
- Evidence: a game project's construction_yard use (anim-b2)
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md Patterns, machine livery) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-010 · 2026-10-23 · A scroll mask that takes in the wall beside a belt moves the wall
- Trigger: Mark on crusher/use: "the conveyor belt looks a little weird when it moves, part of the wall moves with it."
- Hypothesis: the belt polygon included the vertical wall column at its left end, the tan floor above it and the
  pillar at its right end; `scroll` shifts every masked pixel by `dir`, so those moved too.
- Rule: fit a `scroll` region to the belt only (zoom 12x with a 1 px grid, check each edge), never a loose
  parallelogram around it.
- Evidence: a game project's crusher use, anim-b3 (belt poly [[22,88],[25,88],[44,100],[44,105],[40,105],[22,95]])
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md, Rules from use) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-011 · 2026-10-23 · A cart with no context reads as a stray square; a hinge on a long thin cable reads as a wedge
- Trigger: Mark on construction_yard/use: "The blue square on the bottom seems non sensical." While making
  fuel_cell_bank place, a `hinge` on its long power cable drew a solid dark wedge mid-swing.
- Hypothesis: a cart on the ground line with no door or load source has no story; majority-vote rotation of a
  1 to 2 px curve fills the gaps between its strands.
- Rule: use a `cart` only where it visibly leaves or enters something (a door), in the load's own colours (crate
  brown on a grey chassis on storage_yard); otherwise drop it. Bring a cable or pipe in with `telescope` (dir
  `down`) instead of `hinge`; keep `hinge` for solid arms and beams.
- Evidence: a game project's anim-b3 construction_yard use r2, storage_yard use, fuel_cell_bank place
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md, Rules from use) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-012 · 2026-10-23 · `pulse` cannot make already-bright windows read as brighter
- Trigger: habitat_module use (a window wave) failed the noticeable gate: max 1.7% changed, focal luma 25.
- Hypothesis: the lit windows are near the hot colour already, so the pulse moves them a step at most.
- Rule: for lights that are on at rest, carry the motion with a warm `spill` on the facade around each light group
  (same curve as its pulse); that took habitat_module to 24% changed.
- Evidence: a game project's anim-b3 habitat_module use; anim-b5 launchpad_stage_1 use (2.7% to 25%)
- Limit: spill only reaches the 8% share on a big lit area. basic_lab's six small screens with spill still
  peaked at 6.7% (anim-b5): small lights need a moving part or a larger lit surface to carry the use animation.
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md, Rules from use) · helpful 2 · harmful 0 · last_confirmed 2026-10-23

### L-014 · 2026-10-23 · `rotate` on an opaque part punches transparent holes unless `behind: still`
- Trigger: fuel_processor use: a pressure wheel rotated inside the building failed
  `alpha_changed_outside_alpha_regions` (512, then 66 after a disc polygon); the still is fully opaque there.
- Hypothesis: rotate's default `behind` clears the part's pixels that no rotated source pixel lands on, so the
  rim of a rect or polygon part goes transparent.
- Rule: for a part set into the building (wheel, dish face, fan), give the track `"behind": "still"` and a disc
  polygon centred on the real hub; `alpha: true` only for parts against the sky. Also mark `alpha: true` on a
  `shift` or `scroll` zone whose source has semi-transparent pixels (regolith_extractor head).
- Evidence: a game project's anim-b5 fuel_processor use, regolith_extractor use, probe_lab dish
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md, Rules from use) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-015 · 2026-10-23 · `shift` after `scroll` on the same pixels wipes the scroll (both sample the still)
- Trigger: Mark on mine_common use: "make the drill bit spin". The brief already had a spiral `scroll` and a
  2 px drill `shift`; the spin was only visible in the 3 frames where the shift was 0.
- Hypothesis: `fx_shift`, `fx_scroll` and `fx_rotate` all copy from `s.still`, not from the frame being built, so
  the last of two moving effects on overlapping pixels wins outright.
- Rule: never stack two moving effects on the same pixels. Compose them yourself into a frames sheet (scroll the
  bit, then move the drill block, per frame) and paste it with `external` on a zone that covers the travel
  (the project's `make_b6.py`). An arm carrying a hanging load works as `rotate` on the
  arm plus `shift` on the load by the wrist's offset at full angle, same curve (basic_lab: pivot at the
  shoulder, -22 degrees, load `by` [0.1, -7.4]).
- Evidence: a game project's anim-b6 mine_common use (spin visible in all 10 frames), basic_lab use (gate now
  passes noticeable, 9.4% peak vs 6.7%)
- Scope: skill (candidate fix: let shift/scroll/rotate read the current frame, or a `compose` effect)
- Status: promoted: C-20261105-1 (effects.md, Rules from use and the note on track order) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-018 · 2026-10-23 · A thin part cannot carry a use animation at any angle
- Trigger: Colony game Quarry pilot: the wooden derrick (126 px of the sprite) rotated 3 then 8 degrees
  failed `noticeable` both times (peak 1.5%, then 2.2% changed).
- Hypothesis: a thin line moves few pixels however far it swings, and a bigger swing would bend a real derrick
  past what it can do.
- Rule: before briefing, count the part's pixels; under about 3% of the opaque pixels, pick another part or
  building (or add a second track with area) rather than asking for a larger angle or loosening the gate.
- Evidence: the project's anim-work/pilot/Quarry (gates.json both runs)
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md, Rules from use) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-023 · 2026-10-23 · Painted light needs a source: a uniform brighten reads as a lit window, not a fire
- Trigger: the art lead on the Bakery round 2 (whole oven interior multiplied evenly): "the hottest part of the oven is in
  the back, so that is where it should be more white-hot and also the source of the rest of the reflected light in
  the walls and base of the oven". She almost preferred the fainter round 1.
- Hypothesis: real fire light has one hot point and falls off over the surfaces around it; an even gain lifts the
  front floor as much as the fire, so contrast rises but the light has no direction.
- Rule: brighten a fire or lamp with `hotspot` at the deepest, hottest point, `radius` about the opening's size,
  `floor` 0.25 so the far walls still catch some light, and `coreTint` [1, 1, 1] so only the core goes white-hot.
  Include the dark interior pixels in the mask: they are the walls that reflect. Keep the rim near its painted tone: mask by what the fire is, not a bare ellipse, a 2 px edge ring at gain 0.25, hotspot radius the back-to-mouth distance minus 2, floor 0.15, outer lip at gain 0.12 or less (L-026). Even gain with no source was rejected (L-020).
- Evidence: the project's anim-work/pilot-r3/Bakery (gain 1.5, hotspot [75, 57], radius 10: focal 42.8, all gates
  pass; gain 1.1 radius 9 reached only 30); tests/test_sw.py test_brighten_hotspot_is_hottest_and_whitest_at_its_centre
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md, Rules from use) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-030 · 2026-10-23 · On painted art, a polygon around an object also lifts the ground it stands on
- Trigger: the art lead on the Quarry round 4: "there's a little bit of dirt attached to the bottom of the squares when they
  pull up". The part was a polygon around the four blocks; painted edges are soft, so the polygon took a rim of sand
  with them. Her drop of the one-block take ("looks weird because its half the square") was the same cause: the
  polygon cut a block where the eye sees one object.
- Hypothesis: in a painted still the object's boundary is where its colour changes, not a line; any hand-drawn
  shape either cuts the object or takes ground with it.
- Rule: inside a loose polygon, keep only pixels of the object's own colour family (for stone on sand: red minus
  blue below about 52 where the sand sits at 55 and up), keep the largest component and fill pinholes (three or four
  stone neighbours). Lift a whole object as the eye groups it, never part of one. Check with a magenta overlay of the
  mask on a 10x crop before making frames.
- Evidence: the project's anim-work/pilot-r5/Quarry (stone-mask.png, q-r5-look.png; gates pass, focal 55.5)
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md Guards) · helpful 0 · harmful 0 · last_confirmed 2026-10-23

### L-031 · 2026-10-23 · Grow the bare ground from the texture around it, not from one row or column
- Trigger: the art lead on the Quarry round 4: "the dirt it was on doesn't quite look like it blends in with the rest of the
  dirt". L-027's fill mirrored the sand just below each column, so the patch repeated one strip upside down and its
  shading ran the wrong way.
- Hypothesis: painted ground has texture in every direction; a fill that copies along one axis repeats a line the
  eye catches, while a neighbourhood-matched fill continues the brush marks from every side.
- Rule: use `behind: "grow"` (0.4.3): Efros-Leung synthesis from the hole's edge inward, each pixel copied from the
  source pixel whose 5x5 known neighbourhood matches best, random among the closest four, seeded. Limit the sources
  to the ground (`growFrom`, e.g. the warm sand only) so stone or shadow never seeds it. Keep any contact shadow light
  (0.86 to 0.94 of the ground) and on the bare strip only.
- Evidence: the project's anim-work/pilot-r5/Quarry (bare-plate.png); tests/test_sw.py
  test_behind_grow_fills_the_hole_with_the_ground_around_it
- Scope: skill (supersedes L-027's fill rule)
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md Guards and effects.md `behind: grow`) · helpful 0 · harmful 0 · last_confirmed 2026-10-23

### L-034 · 2026-10-23 · Smoke has to travel; bending a painted plume reads as a waving flag
- Trigger: Colony game batch 1 Smoking Hut: the painted plume `bend` about the chimney mouth (amp 3, two periods) passed
  every gate; the art lead: "smoke still looks crappy".
- Hypothesis: a bend keeps the plume one solid shape that wags in place. Real smoke leaves the chimney: puffs break
  off, rise, swell and thin out, so the shape is never the same twice.
- Rule: for smoke or steam, clear the painted plume above the dense part at the mouth and make it travel: the
  project's own smoke strip at an anchor when it has one, or puffs cut from the plume's dense paint rising along the
  plume's own path, fading out (`external` with `soft: "keep"`). Never bend or shift a plume.
- Evidence: the project's anim-work/batch1/picks.json; batch1-r2/make_r2.py
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md Guards) · helpful 0 · harmful 0 · last_confirmed 2026-10-23

### L-036 · 2026-10-23 · Any painted smoke left still reads as frozen, so clear all of it and grow back what it covered
- Trigger: Colony game batch 1 round 2 Smoking Hut: both takes kept the dense painted column over the roof and animated
  only above it; the art lead redid both: "the chimney smoke that is over the roof doesn't animate ... it just sits there".
- Hypothesis: the eye follows smoke down to its source; a static base under moving puffs says "painted on".
- Rule: when animating smoke (or any flow) painted on a still, remove every pixel of it, including where it covers
  opaque art: clear the sky part and grow the covered part back (`behind: grow` style, one source pool per surface,
  e.g. roof tiles above, chimney stone at the mouth), then emit the motion from the true source (the chimney mouth),
  dense and overlapping enough there that the column reads continuous. Take puff texture from the densest opaque paint and multiply its alpha by life and edge fall-off (L-035). Draft with puffs too thin at first: radius
  2.7 px and an edge fall-off of 0.4 at the mouth matched the old column's weight at 96 px.
- Evidence: the project's anim-work/batch1-r3/make_r3.py (grow(), stream_take()); batch1-r3/SmokingHut/cleared-still.png
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md Guards; puff texture added to effects.md, Rules from use) · helpful 1 · harmful 0 · last_confirmed 2026-10-23 (round 3 `stream` kept: "this one is the best")

### L-037 · 2026-10-23 · A lit face and a shaded face are two colour families: cut the part with a polygon
- Trigger: Colony game batch 2 Mine cart: a warm-colour select took only the cart's lit front face (59 px); its shaded side,
  ore and rim stayed behind, so a shift would have split the cart.
- Hypothesis: painted 3/4 views shade each face of a box-like object differently; any colour or hue select picks one
  face.
- Rule: for a solid object (cart, crate, block), draw a loose polygon around the whole object and subtract only the
  background it sits on by value (here the arch's near-black interior, value < 35), not by colour family. Check it
  on a 12x overlay of the still before making frames.
- Evidence: the project's anim-work/batch2/make_b2.py (mine()); batch2/ov-Mine.png (first mask). Recurred in
  batch2-r2 Sawmill: a tan-or-pale select took only the lit crescent of the log's end, the shaded bark beside it
  stayed, and the shifted crescent floated; a polygon minus the doorway dark (value < 85) moved the whole log
  (batch2-r2/make_r2.py, sawmill()).
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md Guards) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-038 · 2026-10-23 · Pick the effect from a 12x overlay of the part, not from the montage
- Trigger: Colony game batch 2 Sawmill: at 6x the grey part read as a round saw blade, so the first brief spun it;
  the 12x mask overlay showed a long diagonal blade, which a spin would turn into a tumbling smear.
- Hypothesis: at 96 px a 25-pixel part has no reliable silhouette at montage zoom; shading suggests shapes it
  does not have.
- Rule: before choosing `rotate`, `shift` or `bend` for a small part, overlay its mask at 12x beside the bare
  crop and read the outline. Rotate only parts that are clearly round or pivoted; a blade or tool strokes along
  its long axis (`shift` 1 px, a 4-frame stroke).
- Evidence: the project's anim-work/batch2/make_b2.py (sawmill()); batch2/ov-Sawmill.png
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md Guards) · helpful 0 · harmful 0 · last_confirmed 2026-10-23

### L-039 · 2026-10-23 · A part going into an opening: clip it by the opening, darken it with depth, and expect it to vanish early
- Trigger: Colony game batch 2 round 2, The art lead on the Mine: "make the mine cart go all the way in the building and then come
  as far out as it can". A plain shift cannot go in: it would slide the cart over the wall.
- Hypothesis: in a 3/4 view a tunnel into a face runs along that face's depth axis ((2, -1) for a left face), so a
  part going in moves up-right and the opening's far jamb hides it after about half its width; the visible travel
  in is short and the rest of the way happens out of sight.
- Rule: once the part is past its rest position, draw it only inside the opening (the arch outline above the
  wall's base line) and blend it toward the interior's mean colour with depth (0.85 at full depth). Move it along
  the track's own axis, read from the planks or rails, not a 45 degree diagonal. Budget the wait inside short (the
  cart is already hidden for the last part of the travel) and the wait outside longer. The plate under the part is
  grown from a pool chosen per pixel: interior dark above the base line, the jamb at the opening's edge, the track
  below the base line (`synthesize` with a `pick` function). `external` with `soft: "keep"` and an `alpha` region
  when the part also leaves the sprite's silhouette.
- Evidence: the project's anim-work/batch2-r2/make_r2.py (mine()); batch2-r2/mine-out.png; passes every gate at
  her quiet bar (48 f at 8 fps).
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md Guards) · helpful 0 · harmful 0 · last_confirmed 2026-10-23

### L-040 · 2026-10-23 · A part that travels must be the whole object, rendered in 3D, not the pixels the still shows
- Trigger: Colony game batch 2 round 3, The art lead on the Mine round 2: "study what a mine cart looks like, not just the visible
  half and make it so that it comes out of the mine correctly and rolls on a track the whole way". Round 2 moved the
  still's cart pixels: only the faces the doorway showed, minus its dark interior, sliding over bare planks.
- Hypothesis: a still shows a part only as far as its pose needs (half in a doorway, no wheels, no rails). Once the
  part travels, the viewer sees what a real one would show, so lifting pixels gives a fragment, and with no track
  under it the motion reads as sliding.
- Rule: when a part travels more than a few pixels, paint the whole object in code. Render it in ground coordinates
  (s along the path, t across, z up, axes read from the still: the track (-1, 0.5) and the wall base (1, 0.45) in the
  Mine) at 4x, then box-filter down for soft edges. Colour each face from a palette sampled on the still's own matching
  face (lit, shaded, top), upper part of the palette, with low-frequency noise and a mid band, so it keeps her paint.
  Give it what carries the motion (wheels on rails, rails over the planks). Occlude by depth, not by screen region:
  a sample behind the wall plane (s < 0) shows only through the opening and darkens with depth. Calibrate the rest
  pose against the still's part (face widths and bottom row), and offer the new rest frame as the idle still so the
  tile does not pop when it starts working.
- Evidence: the project's anim-work/batch2-r3/make_r3.py (draw_cart, draw_rails, Canvas); passes every gate at her
  quiet bar (48 f at 8 fps). Proportions from the still: the first render (half-length 4.2) read as a dark slab;
  2.6 by 3.5, H 5.6 read as a cart.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md Guards) · helpful 0 · harmful 0 · last_confirmed 2026-10-23

### L-041 · 2026-10-23 · A turning part seen at an angle needs per-pixel body coordinates from the model, not a screen rotation
- Trigger: the Sawmill waterwheel, rendered from a Blender model at 42 degrees yaw: a screen-space `rotate`
  turned the wheel in the picture plane, so spokes swept off the wheel's own ellipse; one fitted plane (T = A R A^-1)
  was still wrong for a thick wheel, whose front and back rims sit about 50 px apart at 1024.
- Hypothesis: a wheel seen at an angle is not one 2D shape: every depth layer (front rim, spokes, back rim, hub)
  projects through its own plane, so no single 2D transform moves all of them correctly.
- Rule: when a 3D model exists, render an ID pass and a 16-bit object-space position pass per frame and move the
  painted part by body point (`model_rotate`). `rotate` with `plane` is only the fallback for a thin part with no
  pos pass.
- Evidence: the project's anim-work/sawmill-3d/paint/wheel_loop.py (plane_matrix and warp_back, the abandoned plane
  route; fold_colour, the per-pixel route); renders in sawmill-3d/model/renders/L1_v04_1024_loop (sprite.json
  rings.wheel, pos_*.tif)
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md Parts from a 3D render and effects.md Model rotate) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-042 · 2026-10-23 · A painted wheel turned by one spoke interval does not land on itself; fold it into one sector
- Trigger: the same waterwheel loop: turning the painted wheel by exactly one spoke interval (45 degrees for 8
  spokes) left a seam 2.4 times bigger than the other frame steps, because the painter never makes eight spokes
  alike.
- Hypothesis: a loop of one symmetry interval only closes if the part is exactly symmetric; a painting never is.
- Rule: fold every body point into one canonical sector of the part's n-fold symmetry and take its colour there
  (falling back to other sectors where frame 0 hides it), so every frame shows the same symmetric painted part and
  frame n equals frame 0. Check the seam as the last-to-first step against the median step.
- Evidence: the project's anim-work/sawmill-3d/paint/wheel_loop.py run as `wheel_loop.py
  ../model/renders/L1_v04_1024 ../model/renders/L1_v04_1024_loop trial1/L1_beauty_d60_canny70_s2310001.png
  trial1/plate/L1_beauty_d60_canny70_s2310001.png trial1/loop --match-tone`; trial1/loop/report.json: seam_ratio
  1.003, outside_ok true. The spritewright port gives seam ratio 1.02 and passes every gate on the same inputs.
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md Model rotate) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-043 · 2026-10-23 · Unmatched part pixels take the nearest part colour, never the plate
- Trigger: the same loop: body points that frame 0 shows in no sector (the wheel's edge turning into view) were
  first left to the plate, which showed through as white specks on the wheel.
- Hypothesis: the plate is painted without the part, so any part pixel that falls back to it is a hole in the part.
- Rule: a part pixel with no match takes the nearest matched part colour (grown inward from the matched pixels);
  only pixels the part leaves show the plate. Report the unmatched count per frame and look when it is large.
- Evidence: the project's anim-work/sawmill-3d/paint/wheel_loop.py (the distance-transform fill in main());
  trial1/loop/report.json unmatched_px 9 to 239 of about 29,600 wheel pixels per frame
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md Model rotate) · helpful 1 · harmful 0 · last_confirmed 2026-10-23

### L-044 · 2026-10-24 · A loop for a level's still takes that level's tone references, and starts from the picked candidate
- Trigger: Sawmill session 3: the L2 and L3 wheel loops built with the default (level 1) tone references had a frame 0
  that differed from the approved still by a mean of 3.5 and 5.3 levels over the whole sprite; the round 2 L1 loop
  had been built on seed 2410011 while the art lead picked 2410012.
- Hypothesis: the still was tone-matched to sprites of its own level; a loop that re-runs the tone fit must use the
  same references, or every pixel shifts and the building jumps in colour when it starts working.
- Rule: build every loop from the exact file that was picked, with the references its still used, then compare strip
  frame 0 with the still: only the moving part may differ (L1/L2/L3 here: 675, 675, 676 px, mean 0.5 to 0.65).
- Evidence: the project's anim-work/sawmill-3d/paint/wheel_loop.py `--tone-refs`; batch3/loop_L{2,3}/report.json
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md Model rotate) · helpful 1 · harmful 0 · last_confirmed 2026-10-24

### L-049 · 2026-10-24 · An outcome case that copies its checker and the fixture's source hands the baseline the answer
- Trigger: the first outcome-make-2 A/B passed 3/3 without the plugin. Two of the three runs read
  `evals/check_make_hard.py` (copied in through the case's `files`), whose header named "the 5.5x render", and the
  fixture script copied with it held the true sprite as code.
- Hypothesis: any file in `files` is part of the task; a model checks its work with the checker it finds and reads
  the source that drew the input.
- Rule: copy only the input. Ship a fixture that writes the input from embedded bytes (`outcome2_fixture.py`) and
  keep the builder with the truth and the checker out of `files`; the A/B harness finds a checker missing from the
  run folder in the suite's home. outcome-make-1 still copies both, so its baseline result proves little.
- Evidence: T-20261024-3; evergreen_ab.py `localize` (resolves a script the run folder lacks against the suite home).
- Scope: skill (and artwright)
- Status: promoted: C-20261105-1 (TESTS.md, Case design) · helpful 1 · harmful 0 · last_confirmed 2026-10-24

### L-052 · 2026-10-24 · A painting on the review page needs its own size, not the sprite's 3x pixel zoom
- Trigger: 1920x1080 paintings (a game's loading screen, candidates side by side) went on the click-to-pick page,
  whose `choose` buttons zoom every image 3x with pixelated rendering for 96 px sprites; context-only cards (the old
  screen, the game's other screens) also got Keep, Redo and Drop buttons.
- Hypothesis: the page was built for sprites only; a painting needs natural size scaled smoothly to the page width,
  and some cards are information, not decisions.
- Rule: give a review item `"display": "full"` for paintings and illustrations, and `"kind": "info"` for a card that
  shows context with a note field but no pick buttons.
- Evidence: tests/test_pxw.py test_review_full_size_and_info_items (first made in spritewright 0.5.1)
- Scope: skill
- Status: promoted: C-20261105-1 (brief.md, Review extra) · helpful 1 · harmful 0 · last_confirmed 2026-10-24

### L-053 · 2026-10-24 · A frame built from zeros fails the rest gate on a painted still: transparent pixels carry colour bytes
- Trigger: a generated construction strip's last frame (every built pixel copied from a painted still onto a zeroed
  canvas) failed `rest_frame_identical` with 0 new colours and a visually identical result.
- Hypothesis: painted stills often keep RGB values in fully transparent pixels (alpha 0), and the gate compares
  exact RGBA, so a canvas that starts at (0, 0, 0, 0) differs in thousands of invisible pixels.
- Rule: start every generated frame from a copy of the still and clear only its opaque pixels; draw temporary
  elements over that. Never start from `np.zeros_like(still)`.
- Evidence: a 96x96 house strip, 30 frames: rest_frame_identical false before the change, true after
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md, Rules from use) · helpful 1 · harmful 0 · last_confirmed 2026-10-24

### L-054 · 2026-10-24 · Before an A/B, score a plain ten-line script on the case; if it passes, the baseline will too
- Trigger: outcome-make-3, a real Z-Image render with off-grid shading. A plain script (sprite height / 16, sample
  block centres, nearest palette colour) recovered it exactly once halved for the repository, as did `pxw.py make`.
- Hypothesis: the baseline arm is a model with numpy; anything the obvious script solves, it solves in a turn or two.
  Fractional scales, palettes spread over a set and model shading inside blocks are all within that script's reach.
- Rule: write the obvious plain solution first and run the checker on it (minutes, no cost). Spend an A/B only on a
  case where it fails by more than a pixel the model could fix by looking. Re-check the shipped bytes, not the
  original: resizing a render to fit the repository can make it easier.
- Evidence: T-20261024-4 (plain 3 pixels off at 1024 px, 0 off at the shipped 512 px crop)
- Scope: skill (eval design)
- Status: promoted: C-20261105-1 (TESTS.md, Case design) · helpful 1 · harmful 0 · last_confirmed 2026-10-24

### L-055 · 2026-10-24 · A construction strip's site elements must take colours from the still, with a still-sampled fallback
- Trigger: porting a natural construction generator (stakes, string, stone footing, posts, rafters, ladder drawn in
  colours sampled from the still) to a test sprite with no grey stone; the footing fell back to hard-coded greys,
  colours the still lacked.
- Hypothesis: a sampler keyed to a material (stone: low saturation, mid value) finds nothing on a still built of
  other materials, and any invented fallback breaks the zero-new-colours gate on that still only.
- Rule: every temporary element samples the still by brightness quantile from its material's pixels, and from the
  whole still's opaque pixels when that material is (nearly) absent; never a literal colour. Port a project script
  into the plugin by running both on the original still and comparing the sheets byte for byte before refactoring.
- Evidence: T-20261024-5 (test cottage without stone: 0 new colours after the change; the original house strip
  byte-identical)
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 1 · harmful 0 · last_confirmed 2026-10-24

### L-056 · 2026-10-24 · A natural construction plan needs a roof that differs from the walls in material
- Trigger: choosing three more painted village buildings for natural construction strips; on a log cabin with a
  plank roof (same wood, same tones), no roof outline could be drawn from an 8x grid, while thatch over daub and
  tile over half-timber gave clear outlines and strips that passed every gate first time.
- Hypothesis: the plan's roof polygon and the timber/infill split both lean on a visible change of material at the
  eave; where walls and roof share one material at 96 px, any outline is a guess and the roof would rise as wall or
  the walls as roof.
- Rule: before writing a natural plan, check at 8x that the roof's lower edge is a material change you can trace
  (thatch, tile or shingle over timber, daub or stone). If walls and roof are the same material, leave the building
  for another build order rather than guess the outline. A dome, chimney or porch of the wall material is fine: it
  rises with the walls, if it stands on the ground (a chimney on the roof slope stays in the roof, L-066).
- Evidence: three strips (thatch over daub; tile over half-timber with a stone oven dome; tile over half-timber with a
  chimney) passed every gate on the first run and read as a site going up; one same-wood log building was set aside.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 2 · harmful 0 · last_confirmed 2026-10-25 · log-and-plank buildings superseded by L-065

### L-057 · 2026-10-25 · Temporary construction lines outside the finished silhouette read as chatter
- Trigger: a viewer watching natural construction strips: 1 px rafters, laths, wall plates and string ran out over
  the sky past the finished roof and all vanished on the last frame; "visual chatter instead of scaffolding".
- Hypothesis: a line the finished building does not explain, ending where the building is empty, reads as noise at
  game scale; inside the silhouette the same line reads as structure the roof or wall then covers.
- Rule: clip every temporary site element to the part that explains it (rafters and laths to the roof, posts and
  plates to the walls below the gable, string, footing and ladder to the silhouette), drop clipped specks under
  4 px, and gate on 0 pixels drawn where the still is fully transparent on any frame. Real scaffolding only with
  visible thickness and judged at 1x.
- Evidence: T-20261025-1 (four strips from up to 39 px outside a frame to 0; the old line positions kept)
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 3 and Guards) · helpful 1 · harmful 0 · last_confirmed 2026-10-25

### L-058 · 2026-10-25 · Smoke tied to a game state belongs in one reusable overlay strip, not each sprite's loop
- Trigger: a game owner asked for chimney smoke to show which buildings burn fuel (warm in winter) after several
  active loops had smoke painted in; baked smoke could not be switched by state and differed per building.
- Hypothesis: smoke is ephemeral and generic; the engine's overlay system can show or hide one strip per anchor
  from any rule, while a loop with smoke baked in ties the smoke to that loop's state.
- Rule: make one transparent, seamless smoke strip (puffs of the art's own painted smoke rising, leaning, swelling,
  thinning) with its emission point as the pivot, place it per building at the chimney mouth, and clear painted
  smoke from stills that will carry the overlay. Keep smoke out of active loops.
- Evidence: one 48-frame strip and two variants previewed over eight painted buildings with thatch, tile and wood
  roofs; no per-building art needed.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md Guards) · helpful 0 · harmful 0 · last_confirmed 2026-10-25

### L-059 · 2026-10-25 · A natural plan's roof outline is traced on a grid, not masked by colour
- Trigger: seven thatch-over-timber village buildings for natural construction strips; a hue, saturation and value
  mask for the straw thatch, closed and hole-filled, came back as the whole building: the daub and the lit timbers
  share the thatch's straw tones.
- Hypothesis: painted art at 96 px lights walls and roof from the same warm key, so their colours overlap; what
  separates them is the eave's line and texture, which an eye reads on a grid and a colour threshold does not.
- Rule: trace the roof polygon by hand on an 8x grid with 4 px lines and the ground diamond drawn (eave, ridge, left
  overhang strip and the gable's bargeboard), as for the first strips; use a colour mask only to check the trace.
- Evidence: the colour mask covered the gable wall on all seven; the hand traces gave seven strips that passed every
  gate on the first run (rest frame identical, 0 new colours, 0 px outside the silhouette). Confirmed on two more
  batches of six (tile and slate roofs too, and open-sided workshops), all passing on the first run.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 3 · harmful 0 · last_confirmed 2026-10-25

### L-060 · 2026-10-25 · Desync copies of a loop with a random hold on frame 0, not a random start frame
- Trigger: a game owner wanted two copies of one building not to animate in step; one building's idle still is its
  loop's first frame so a cart doesn't jump when work starts and stops.
- Hypothesis: a random start frame breaks that seam on every start; holding frame 0 for a random part of one cycle
  desyncs copies just as well and every start still begins on the idle still.
- Rule: when advising the engine side of a loop shared by many copies, start the clock at a random negative value in
  (-one cycle, 0] and show frame 0 until it passes 0. One-shot strips (placement) start at once.
- Evidence: written as a nine-line engine change with a before and after preview of three copies; the cost is the
  still showing for up to one cycle after work starts.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md Guards) · helpful 0 · harmful 0 · last_confirmed 2026-10-25

### L-061 · 2026-10-25 · A pixel grid read from a handful of edges is chance, not a grid
- Trigger: a book pass (Gonzalez and Woods on telling a spectral peak from noise) and a probe: a smooth render saved
  as JPEG had one or two colour steps over the detection tolerance, and `snap` returned scale 57 (coherence 1.0)
  and copied it to the axis with no edges, turning the image into 13x13 mush.
- Hypothesis: any period lines up one or two edges perfectly; with k random edges the best of the candidate
  periods reaches about 2.6/sqrt(k) one time in 20 (simulated: k 8 0.91, k 16 0.69, k 40 0.43), so a fixed 0.5
  line accepts chance up to about 25 edges.
- Rule: require at least 8 edge positions and a coherence above 2.8/sqrt(k) (and 0.5); copy a scale to an empty
  axis only when it rests on 16 or more edges. A real 16 px sprite has about 10 edges at coherence 0.94-0.95, just
  inside the line; do not raise it without a fixture that small.
- Evidence: the JPEG and a twelve-random-band fixture now return scale 1; 304 real ComfyUI renders give the same
  scale as before (12 grids found both times); all earlier snap tests pass.
- Scope: script
- Status: promoted: C-20261105-1 (recipe.md, snap) · helpful 0 · harmful 0 · last_confirmed 2026-10-25

### L-062 · 2026-10-25 · Background-coloured pixels inside a sprite are often meant; clearing holes is opt-in
- Trigger: the book pass proposed clearing enclosed background (a ring's hole stayed magenta). Turned on by default,
  it failed three tests: a sky-coloured window inside an outline, and the real Z-Image render (outcome-make-3),
  whose interior shares the sky tone and came back 4 pixels wrong.
- Hypothesis: renders on a flat background reuse that colour inside the subject (glass, a window, a highlight);
  only the person knows whether an enclosed patch is background.
- Rule: `background.holes` (or `bg --holes N`) is off by default; the skill names when to turn it on (a ring, a
  handle, a gap between an arm and the body).
- Evidence: the three tests pass with it off; the ring fixture clears its 64 px hole with `holes: 4` and keeps a
  1 px highlight of the background colour.
- Scope: script
- Status: promoted: C-20261105-1 (pixelwright-make SKILL.md, Choosing) · helpful 0 · harmful 0 · last_confirmed 2026-10-25

### L-063 · 2026-10-25 · A steady move needs the frame count to divide the distance, not the reverse
- Trigger: the new cadence report, run over the effects on the test machine, flagged a 4 px belt scroll over 8
  frames (steps 0, 1, 1, 0, 0, 1, 1); the first fix written into the skill said to make the frame count a multiple
  of the period, which is exactly that case.
- Hypothesis: a linear move of d pixels over n frames moves d/n a frame; whole-pixel rounding gives equal steps only
  when n divides d. More frames than pixels means stalls, not smoothness.
- Rule: for a linear `scroll` or `shift`, choose n so that it divides the period or the distance (8 px in 4 or 8
  frames, not 6; 4 px in 4, not 8). When more frames are needed, hold frames on purpose in the curve.
- Evidence: period 8 over 6 frames steps 1, 2, 1, 1, 2; period 4 over 8 stalls every other frame; period 4 over 4
  steps 1, 1, 1 (TestRound2Gates).
- Scope: skill
- Status: promoted: C-20261105-1 (timing-and-gates.md, Timing, and pixelwright-animate SKILL.md step 3) · helpful 0 · harmful 0 · last_confirmed 2026-10-25

### L-064 · 2026-10-25 · Open-sided buildings take the same natural plan; the posts are the walls
- Trigger: four open-sided village workshops (a thatch roof on corner posts over a floor of benches, vats, dressed
  stone or market stalls with awnings) were set aside for a natural construction strip, on the guess that the walls
  needed a posts-only reading with no infill.
- Hypothesis: the wall rise reveals the still's own pixels course by course inside the silhouette, so whatever
  stands under the eave (posts, goods, awnings) rises with it, and the empty gaps between posts stay empty because
  they are transparent in the still.
- Rule: give an open-sided building the ordinary natural plan (roof polygon traced to the thatch, eave on the
  bottom of the roof over the visible face, wall height from the ground diamond to the eave less about 4 px). Don't
  write a posts-only variant unless a strip shows infill where the still has none.
- Evidence: weaving, tanning, stone-dressing and market sheds passed every gate on the first run (rest frame
  identical, 0 new colours, 0 px outside the silhouette) and read at 1x and 3x as a frame going up and being fitted
  out; awnings under the eave rose with the walls without help.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 1 · harmful 0 · last_confirmed 2026-10-25

### L-065 · 2026-10-26 · A log wall is laid whole, a log at a time; a plank roof board by board
- Trigger: a log cabin with a plank roof, set aside under L-056, was the next building to construct. The roof
  outline traced fine by hand on an 8x grid (L-059 had replaced colour masks since); the natural plan itself was
  wrong for it: its timber-then-infill split takes a log wall's dark seams as timber and raises them before the pale
  logs, and its corner posts and wall plates belong to a frame the cabin does not have.
- Hypothesis: a log wall has no frame and no fill: each course is one log, seam and face together, and the logs of
  the two faces interlock at the corners, so they go down in turn. A plank roof is nailed on board by board across
  the rafters, not laid in courses from the eave like thatch.
- Rule: for a log building give the natural plan `"walls": "logs"` (course 3 px at 96 px art) and, for a plank roof,
  `"roofOrder": "boards"`. Trace the roof polygon over the whole top rim, a couple of pixels into the sky: a rim
  pixel left out of the polygon counts as gable and rises with the gable's logs as a stray line ahead of the roof.
  A stone chimney at the apex is notched out of the roof polygon and rises with the gable.
- Evidence: a painted log lodge (plank roof, antlers, a hide on the wall, a stone chimney) passed every gate on the
  first run (rest frame identical, 0 new colours, 0 px outside the silhouette) and read at 1x and 3x as a cabin going
  up log by log; the first trace sat 2 px under the top rim and showed a line floating at the rake in two frames,
  fixed by moving the trace up. Test `test_natural_logs_lay_whole_courses_and_boards_from_the_front`; removing the
  board order fails it.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2 and effects.md Patterns) · helpful 1 · harmful 0 · last_confirmed 2026-10-26

### L-066 · 2026-10-28 · Notch a chimney out of the roof only if it reaches the ground
- Trigger: a log building's stone chimney, notched out of the roof polygon as L-056 allows, appeared floating above
  the half-built walls for several frames before the rafters, because it stands on the roof slope, not the ground.
- Hypothesis: the wall rise reveals everything outside the roof polygon from the ground up to the wall height and
  beyond; a stack whose base is on the roof has nothing under it until the roof is laid, so it hangs in the air.
- Rule: before notching a chimney, lantern or belfry out of the roof, follow it down at 8x: notch it only when its
  masonry runs to the ground diamond. When it sits on the roof, keep it inside the roof polygon so it arrives with
  the roof covering.
- Evidence: the floating stack was gone on re-run with the chimney inside the polygon, gates unchanged (0 px outside
  the silhouette, 0 new colours); a 144 px building with a roof chimney and a lantern kept both in the roof and
  read cleanly the first time.
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md, Natural construction) · helpful 1 · harmful 0 · last_confirmed 2026-10-28

### L-067 · 2026-10-29 · A dug site is built from the floor out, its props last
- Trigger: a quarry (a stone rim round a sunken floor, a crane and ladders, no roof) had no build order: the natural
  plan needs a roof, eave and ridge, and raising the rim by height above the near ground line lifts the back of the
  ring long before the front.
- Hypothesis: a pit reads as built when the ground is cleared first, the rim is stacked round the ring like a wall
  seen from above, and the tools arrive last. A prop's polygon also takes the ground beside it, so it leaves a hole
  until it goes up unless that ground is filled in.
- Rule: use `walls: "pit"`: trace the floor polygon and each prop, give a prop over sand or stone a colour select
  (`wood`), and let unplaced props show the ground under them. Judge the 1x row: a gap in the floor or rim reads as a
  mistake, not as work in progress.
- Evidence: on a 96 px quarry the first pass left a green gash where the crane's polygon cut the floor; with
  `select: "wood"` it became dotted holes; with the ground fill it was gone. Every gate passed on each pass, 0 px
  outside the silhouette, 0 new colours; the gates never saw the gash.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 1 · harmful 0 · last_confirmed 2026-10-29

### L-069 · 2026-10-30 · Scaffolding follows the footprint, reaches the eaves, and stays open work
- Trigger: the game's owner saw the ring scaffold on square buildings and said nobody builds a round scaffold round a
  square house, and that the rows of planks were too many for a low-tech crew; the ring looked right only on round sites.
- Hypothesis: a pre-industrial pole scaffold reads as real when it copies how one is put up: poles a little outside each
  wall with one on every corner, ledgers about head height apart, planks only at the working levels, and no higher
  than the eaves the roofers work from.
- Rule: square and oblong buildings take `scaffold: "walls"` (the ground diamond at 1.05, a pole on each corner);
  `"ring"` only for round pits and towers. Defaults: a ledger every 9 px, a bay of about 26 px, a 2 px deck at every
  second ledger, and walls height = wall height + 3. A boarded front and a ledger every 4 px read as a crate; a ring at 1.15 with a pole every 9 px ran off the canvas and read as a basket (L-068).
- Evidence: a 3x3 thatched house and a brick shed (96 px) read as pole scaffolds at 3x after the change; a round pit
  takes one ledger and a ring of poles. All gates passed, last frame identical.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 1 · harmful 0 · last_confirmed 2026-10-30

### L-070 · 2026-10-30 · A part added to a shipped still is lifted from a donor, then every strip is re-made from it
- Trigger: a set of painted stills already had placement and active strips when the owner asked for a chimney on
  every heated building; patching only the still would make the chimney pop in on the strip's last frame.
- Hypothesis: a part copied from another sprite of the same set matches its light, palette and scale with no render;
  a saturation mask (stone is grey, thatch and shingle are not) lifts the part without its roof. Strips built from the
  still rebuild toward the new still for free when the part's rectangle joins the region it rests on.
- Rule: lift the donor part with a low-saturation mask (HLS saturation under about 0.22, alpha over 200), set its base
  a few rows into the roof on the ridge or the near slope so it covers only roof, then add its rectangle (1 px margin)
  to the roof region's `polys` and re-run the placement plan, not a per-frame stamp. In an active strip, stamp every
  frame only after checking the patch area is identical to the still in all of them. Check the arrival at 2x: the
  part must come with the roof covering, never before it (L-066).
- Evidence: fifteen 96 px stills got a 9x16 stone stack from one donor; all fifteen strips re-made from the new stills
  passed every gate first run (0 px outside the silhouette, no new colours, last frame identical); two 32-frame active
  loops were static under the patch. Two placements were moved by eye (one clipped a tower, one floated).
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md Guards) · helpful 1 · harmful 0 · last_confirmed 2026-10-30

### L-071 · 2026-10-30 · A pit prop over a lumpy floor smears; keep props to what stands against the sky
- Trigger: a round dug site with a shed on its rim, a wooden frame in the middle and a ladder down its side; with all
  three as `props`, every frame before they rose showed vertical streaks where their polygons cut the clay. The gates
  passed every run and saw none of it.
- Hypothesis: the ground filled in under a waiting prop is stretched from the nearest built pixels; over a flat sand
  floor that reads as ground, over a mottled clay rim it reads as smeared columns.
- Rule: make a prop only of the part that stands against the sky (the shed above the rim line). Parts that lie on
  the floor or the rim (a frame, a ladder) go with the dig or the rim. Judge the 1x and 3x rows, not the gates.
- Evidence: three passes on one 96 px still: three props streaked in frames 5 to 23; dropping the frame cleared the
  middle; cutting the shed polygon at the rim line and dropping the ladder cleared the rest. Gates passed all three.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 1 · harmful 0 · last_confirmed 2026-10-30

### L-072 · 2026-10-30 · A fenced yard is a pit with a clear floor
- Trigger: a fence round a bare (transparent) yard with a thatched hut at the back, built with the pit order; the
  hut's area showed pale vertical columns in every frame before it rose. Gates passed.
- Hypothesis: the ground grown into a waiting prop comes from the nearest pixel with any alpha; in a bare yard those
  are alpha 1 to 3 speckles and a soft-edged ramp, stretched upward into columns.
- Rule: a fence round bare ground takes the pit order (fence as rim, yard as floor, hut as prop) with
  `"propGround": "clear"`, so the hut's area stays empty until it rises. Walls and thatch of the same straw tone rule
  out the frame order (the roof must differ from the walls).
- Evidence: one 96 px still, two passes: grown ground streaked frames 5 to 24; `clear` left a clean empty yard, gates
  pass on both. Test `test_natural_pit_prop_ground_clear_leaves_a_waiting_prop_empty`.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 1 · harmful 0 · last_confirmed 2026-10-30

### L-073 · 2026-11-01 · A camp is a pit whose props go up one at a time
- Trigger: a clearing with two tents and a fire ring, built with the pit order: all three props rose as one bottom-up
  wipe, the flame was lit before the tents stood, and `propGround: "clear"` left a hole showing grass where the
  flame waited inside the stone ring. Pixels between the polygons fell into the rim and drew a thin arc and a stick
  over the sky early on. Gates passed every time.
- Hypothesis: props were one merged mask on one timeline, and the empty-or-grown choice was global; a tent over sky
  wants empty, a flame over a fire bed wants the ground grown up from below.
- Rule: list the props in build order with `"propOrder": "each"` (each takes an equal slice of the props timeline),
  and give `"propGround"` a list of the props to leave empty (tents, huts over sky), so the rest show grown ground.
  Narrow a flame prop with `select: "warm"`. Every opaque pixel outside the floor and props is rim: print the rim
  mask and give stray pixels between polygons to the floor or the prop they touch. No scaffold round tents.
- Evidence: one 96 px still, six passes judged on the 1x and 3x rows. Test
  `test_natural_pit_prop_order_each_raises_props_one_after_another`.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 1 · harmful 0 · last_confirmed 2026-11-01

### L-074 · 2026-11-01 · A stone building takes no timber roof stage; a small structure takes no scaffold
- Trigger: a reviewer rejected two strips made with the ordinary frame order: an all-stone furnace got rafters and a
  wooden roof frame inside it, and a 48 px well got a pole ring scaffold. A first stone pass with the log order also
  stood the stack's top rim early (a floating ring), and a well roof traced as a tight polygon left its outline
  pixels to the rim, so they drew before the roof.
- Hypothesis: the log order measures each course from the sloped ground diamond, so pixels over its low side count
  as low; the part above `wallHeight` becomes gable on the gable timeline; and a polygon fill leaves out its own
  boundary pixels.
- Rule: a building of stone only (furnace, kiln, tower) takes `"walls": "logs"` with the whole mass as walls, the
  stack's dark mouth as the only `roof`, `"rafters": 0`, eave and ridge lines laid outside the roof polygon (so no
  ridge pole or laths draw), no ladder or scaffold, a near-flat `groundBase` (same corner x, y within 3 px) and
  `wallHeight` above the top row so nothing counts as gable. A small structure (a well) takes no scaffold: the pit
  order with the water as floor, the stone ring as rim, props in build order (posts with their gear, then the roof)
  with `"propOrder": "each"` and `"propGround"` listing the roof. Trace a roof prop as a generous box over everything
  above the eaves, posts starting just below it. Keeping the posts' lower parts with the rim made the bucket and
  stubs stand in the water before the stones: worse.
- Evidence: a 96 px furnace (three passes) and a 48 px well (five passes), judged on the 1x and 3x rows; the gates
  passed every time.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 1 · harmful 0 · last_confirmed 2026-11-01

### L-075 · 2026-11-01 · A fire is lit after the building stands; a stack mouth is laid with its rim
- Trigger: a reviewer rejected a furnace strip built per L-074: its hearths glowed from the first course, and the
  stack's dark mouth, traced as the only roof, landed four frames after its rim, so the rim showed as a hollow ring
  over the sky. A well whose water was dug before its ring floated apart in the first frames.
- Hypothesis: the site effect reveals the still's own pixels, glow included, in build order; a part laid on a later
  timeline than the stones round it leaves a hole; a floor dug before its rim has nothing round it.
- Rule: darken a fire or glow while the building goes up and light it last, from the bed up: swap its pixels for
  the still's own dark stone colours matched by brightness rank (no new colours), inside a box round each hearth (a
  colour mask alone takes reddish stones too), leaving partly transparent pixels alone. Lay a stack's mouth with its
  rim (the plan's roof a few top pixels). In the pit order start the rim before the floor (`walls` [0, 12], `dig`
  [9, 14]) when the floor is water or anything that cannot stand alone.
- Evidence: a 96 px furnace and a 48 px well, two passes each after review, judged on the 1x and 3x rows.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 1 · harmful 0 · last_confirmed 2026-11-01

### L-076 · 2026-11-02 · A still that shows the working state is not the idle still
- Trigger: a reviewer said a furnace was shown lit while idle. Its only still had glowing mouths, the active loop
  brightened them, and the construction strip (L-075) lit them on its last frame, so an idle furnace looked busy.
- Hypothesis: a painter draws the building at its most characteristic, which for a fire, a mill or a smoking
  chimney is the working state; the engine shows the still whenever the building is not working.
- Rule: before animating, ask whether the still shows the working state (fire, glow, smoke, open sluice). If so,
  make a cold idle still and use it as the base tile and the construction strip's last frame, with no lighting step;
  the lit art stays the active loop's base. Make the cold parts with an image edit of the painting ("put the fires
  out; keep everything else the same") and graft only the changed regions back: the edit repaints the whole picture
  (lighter, outlined), so take the boxes round each hearth and any vent, widened to the firelight on nearby stone,
  scale the edit's brightness so its stone matches the still's stone, and give each pixel the nearest-brightness
  colour from the still's own neutral stone in those boxes. Nothing outside the boxes moves and no colour is new.
- Evidence: a 96 px furnace; four edits at 1 MP, all kept the arches; rank mapping left the openings too light,
  brightness matching gave dark, empty mouths; a first box missed the firelit ledge and a glowing vent.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 1 · harmful 0 · last_confirmed 2026-11-02

### L-077 · 2026-11-02 · A changed still means every strip that rests on it is re-made and re-shown
- Trigger: a still was repainted (dark openings given an interior) and installed. The construction strip was re-made,
  but the review GIF built from the old frames was not, so the reviewer still saw the old art and asked whether the
  animation had been forgotten.
- Hypothesis: the still is the rest frame of several outputs (construction strip, any loop built on it, contact
  sheets, review GIFs and pages), and each is a copy made earlier; the gate only checks the one strip just made.
- Rule: after any change to a still, list everything that starts or ends on it (every `*Place`/use/active strip whose
  rest frame is that still, plus every GIF, contact sheet or pick page showing those strips), re-make each in the same
  change, run its gates (`rest_frame_identical` must pass against the new still), and re-publish the review media
  before saying it is done. Never report a still change without the strips and media that show it.
- Evidence: a 96 px furnace; the strip was re-made and passed, the shared GIF still showed black openings until it
  was rebuilt from the new frames.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 0 · harmful 0 · last_confirmed 2026-11-02

### L-080 · 2026-11-02 · Low or wide sites: no scaffold, and no prop over painted ground
- Trigger: a construction batch with fenced yards and a shed on a long dock. The walls scaffold round a low fence
  or round a dock and moored boat drew thin poles and ledgers far above anything in the still, reading as wire. In a
  yard with painted grass, a prop with the default ground fill left vertical smears under it until it rose; with
  `propGround: "clear"` it left a bare hole in the grass instead.
- Hypothesis: the scaffold is sized from the ground diamond and the eave, so on a footprint much wider than it is
  tall it is mostly empty frame. The ground fill can only guess what the prop hides, and painted grass shows the
  guess.
- Rule: leave the scaffold off fenced yards, docks and anything under about a third as tall as it is wide. In a
  pit-order yard whose floor is painted, make a building that stands on the floor part of the rim (it rises with
  the fence) and keep props for things against the sky, such as trees, with `propGround` naming only them. Keep
  `"clear"` for yards whose floor is bare.
- Evidence: two 192 px yards and a 96 px dock re-made this way; at 1x and 3x the fence, cottage and tree read as
  built in order with no stray lines or smears.
- Scope: skill
- Status: promoted: C-20261105-1 (effects.md, Natural construction) · helpful 1 · harmful 0 · last_confirmed 2026-11-02

### L-081 · 2026-11-03 · An upgrade strip builds the new level over the old one
- Trigger: a level 2 building's strip that started on an empty site would pop the standing level 1 away. The first
  fix tore the old building down roof first, then built the new one; the reviewer did not want to see it go down
  and up, and the scaffold's back half was drawn in front of the old building.
- Hypothesis: each level is its own painting (1 to 16% of pixels shared in a 12-pair sample), so nothing carries
  over pixel for pixel, but an upgrade reads as work on the standing building, not a demolition.
- Rule: give the natural plan `before` (the previous level's still). The old building stays inside the new
  silhouette until the new work covers it (no holes), only what sticks out past it is wiped from the ground up over
  `wipe`, and everything on the back half of the new site (scaffold, footing, string, corner post and plates on
  the B corner and the R-B and B-L edges) draws behind it, the front half in front. Keep the wipe edge ragged.
  Every new layer added to an upgrade needs the same front or back call: the old building is a depth layer.
- Evidence: cottage-to-house pilot at 1x and 2x: the new frame rises round the cottage and the tiles cover the
  thatch; no hole, scaffold round it, back footing hidden by the cottage; gates pass.
- Scope: skill
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 1 · harmful 2 (the teardown version; the back footing drawn over the old building) · last_confirmed 2026-11-03

### L-082 · 2026-11-03 · An upgrade's old roof leaves scraps after the new roof lands
- Trigger: review of five upgrade strips built over a previous level at 3x. The late frames showed old-roof pixels and laths along the ridge, detached fragments in the sky, and rafters running past both silhouettes where a long wing changed the footprint. The gates passed all of it.
- Hypothesis: old pixels stay while they are inside the new silhouette, so the roof reveal's ragged edge exposes them until the rest frame. Rafters follow the traced ridge and do not know where either silhouette ends.
- Rule: with `before`, look at the last five frames at 3x. Once the roof has landed, show the still's own pixels in the roof region and clear detached fragments on earlier frames. Set `rafters` to 0 when they would cross open sky. A gate for detached fragments and for rafters outside the old-plus-new silhouette would catch this; none exists yet.
- Evidence: all five strips had the scraps, fixed by a post-pass from frame 26 of 30, with the rest frame identical to the still. One strip with a changed footprint needed `rafters: 0`.
- Status: promoted: C-20261105-1 (effects.md, Natural construction) · helpful 1 · harmful 0 · last_confirmed 2026-11-03

### L-084 · 2026-11-03 · `sparks` `vy` must be a range
- Trigger: TypeError with `vy: -1.5`.
- Hypothesis: the effect unpacks `[min, max]`, and `references/effects.md` does not say so.
- Rule: pass `vy` as `[min, max]`.
- Evidence: `vy: [-2.0, -1.0]` passed.
- Status: promoted: C-20261105-1 (effects.md table, `sparks`) · helpful 1 · harmful 0 · last_confirmed 2026-11-03

### L-086 · 2026-11-04 · One rafter grid only fits a two-sided roof
- Trigger: a reviewer saw that the top frame on hipped, L-shaped and courtyard roofs matched neither the old building nor the new one.
- Hypothesis: one eave and one ridge make a single flat plane of parallel lines, which is the shape of one slope of a gable and nothing else.
- Rule: for any roof that is not a plain gable, give the plan `roofFaces`, one `[eaveA, eaveB, ridgeB, ridgeA]` per visible face, traced on the new still and checked with an overlay. Two ridge points can meet for a hip. Skip spires and tower caps. Rafters may stand over open sky when the new roof will fill it, since they then preview the new shape.
- Evidence: four upgrade strips re-made. Their frames follow the hips and wings; each face took one read of a grid sheet to trace.
- Status: promoted: C-20261105-1 (pixelwright-animate SKILL.md step 2) · helpful 1 · harmful 0 · last_confirmed 2026-11-04
