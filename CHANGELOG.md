# Changelog: pixelwright (formerly spritewright)

Every change to [README.md](README.md) and its companions, newest first, each with the reason. Reasons cite findings in [RESEARCH.md](RESEARCH.md) (`R-`), lessons in [LEARNINGS.md](LEARNINGS.md) (`L-`), and test runs in [TESTS.md](TESTS.md) (`T-`). State in `evergreen.json`. Protocol: MAINTENANCE.md.

Entry shape: see the line under the newest entries.

### C-20261231-1 · 2026-12-31 · Route: many small sprites from a seed go to procwright (1.54.8)
- because: the hub had no route for creatures, items or offspring grown from a seed, which procwright's generators draw without art. Checked on 35 pictures (7 kinds, 5 seeds each): `bg --holes 1 --tol 1` cut every cell of the flat ground and none of the sprite.
- files: skills/pixelwright/SKILL.md (Route), version fields. No code changed.

### C-20261226-5 · 2026-12-26 · From 3D: versions of one model share a palette (1.54.7)
- because: one rocket was rendered with three different cargoes into three sheets. Each sheet learnt its own 18 colours, so the same hull came out in other colours in each. Compared with and without a shared palette: 13 against about 3,000 different pixels in the pictures where the cargo is hidden.
- files: skills/pixelwright-make/references/from-3d.md (What rendersheet does, point 2), version fields. No code changed.

### C-20261226-4 · 2026-12-26 · Recipe: a hull burning through air, and heap clouds (1.54.6)
- because: a ship's descent through nine kinds of air was drawn in code. The first shock stood out as wings, the first clouds looked like bubbles, and a flame cut short was a square block.
- files: skills/pixelwright-animate/references/effects.md (A hull burning through air), version fields. No code changed.

### C-20261226-3 · 2026-12-26 · From 3D: an object that enters the picture stays whole in its frames (1.54.5)
- because: a landing strip 384 px high played in a game that showed 550 px above the ground. The ship was cut off by the top of its frame in open sky; the mock-up ended at the frame and did not show it.
- files: skills/pixelwright-make/references/from-3d.md (Beside painted sprites), version fields. No code changed.

### C-20261226-2 · 2026-12-26 · Glow in Unity: "Multiply with Mask", not "Additive" (1.54.4)
- because: work queue, item 16. The maps of `normals --materials` were lit in Unity 6000.7.1 with URP 2D. The recipe's advice was from the documents and wrong: an additive light on the mask turned a yellow flame white.
- files: skills/pixelwright-make/references/recipe.md (What glows and what shines). No code changed: the mask lit the flame only, and the normal map was right from all four sides. Program: ai-docs/notes/2026-12-26-unity-material-maps.cs.

### C-20261226-1 · 2026-12-26 · `snap` leaves plain single sprites at their own size (1.54.4)
- because: work queue, item 18. A shape without an outline has no detail one pixel wide, and its few steps fit some grid: one frame of a waving flag, 48 px wide, came back as 13 x 12.
- files: skills/pixelwright/scripts/pxw.py (`snap_auto`, `snap_repeats`, `fine_steps`), tests/test_make.py (TestPlainSprites), pixelwright-make SKILL.md and references/recipe.md, version fields
- **Output changes** for `snap` and `make` on sprites with hard alpha and up to 64 colours, where a grid was found and most straight pieces of the edges, or nearly all the steps in one direction, are much shorter than its cells: they come back as they are. On drawings not used for tuning, misreads fell from 23% to 0% for plain shapes, 18% to 1.7% for waving flags, 17% to 2.6% for outlined figures and 53% to 11% for flags that wave by a pixel or two; plain sheets went from 4.4% to 0.4%. Hard enlargements are unchanged; of 2,880 with wavering cells about 10 more are lost.
- The recipe for interface sheets now says why `--scale` is needed (item 15, ruled out): a model draws the parts of one sheet with different cell sizes.

### C-20261225-16 · 2026-12-25 · A wrong palette file or colour is an error with its line, not a traceback (1.54.3)
- because: work queue, item 14. A line with a word of six or eight letters, or a number over 255, ended in a Python traceback instead of the JSON object every command prints.
- files: skills/pixelwright/scripts/pxw.py (`parse_rgb`, `ColourError`, `load_palette`, `main`), tests/test_make.py (TestWrongColours), version fields
- The error names the line and what is expected there. A mistyped colour in any option or recipe is reported the same way.
- **Output changes** for palette files that start with a byte order mark, as some Windows editors write: their first colour was dropped without a word and now counts. Every other file gives the same colours as before.

### C-20261225-15 · 2026-12-25 · `snap` leaves sheets of repeated parts alone (1.54.2)
- because: work queue, item 13. A sheet of copies or frames has edges only on fractions of its layout's spacing, so some grid always looked clear, and ten copies of a few edges passed for ten times the evidence. A sheet of 96 x 64 px came back as 12 x 8.
- files: skills/pixelwright/scripts/pxw.py (`snap_auto`, `snap_bent`, `one_copy`, `_short_runs`, `snap_grid`), tests/test_make.py (TestRepeatedParts), pixelwright-make SKILL.md and references/recipe.md, version fields
- **Output changes** for `snap` and `make` where the grid found is doubted: a drawing that repeats, and one copy of it that has runs much shorter than the cells or, for a bent grid, does not give the same cells alone. The sheet then stays as it is or takes the cells of the copy, which also repairs enlarged sheets that were read 2 to 8 times too coarse. On sheets not used for tuning, misreads fell from 31% to 4.4% for plain shapes and from 9.6% to 2.5% for real pixel art; of 2,214 enlarged sheets one is lost and one gained.
- A cell at the very edge of a smooth enlargement could cover no pixel and came out empty; it now takes the last pixel's colour.
- Still open: a single plain sprite whose steps fit a grid (queue, item 18). Numbers: ai-docs/notes/2026-12-25-sheets-measured.md.

### C-20261225-14 · 2026-12-25 · From 3D: beside painted sprites, and objects that travel (1.54.1)
- because: user request. A lander built from a 3D model looked like plastic beside a painted set until its render was repainted and projected back.
- files: skills/pixelwright-make/references/from-3d.md, version fields

### C-20261225-13 · 2026-12-25 · `normals --materials`: maps for glow, roughness and metal (1.54.0)
- because: work queue, item 8. A normal map alone lets a lantern go dark with the room and steel look like cloth.
- files: skills/pixelwright/scripts/pxw.py (`load_materials`, `material_maps`, `_night`, `cmd_normals`), tests/test_make.py (TestMaterials), pixelwright-make SKILL.md and references/recipe.md (What glows and what shines), README.md, version fields
- Materials are given per colour as JSON, with a box where two parts share a colour; nothing is guessed. Red holds glow, green roughness, blue metal; the glowing pixels also come alone, and `--relit` draws a dark room with and without the materials. Colours the sprite lacks and pixels in two materials fail. No depth map. Without `--materials` nothing changes. Sources for the channels: ai-docs/notes/2026-12-25-material-maps-measured.md.

### C-20261225-12 · 2026-12-25 · `swap --step` finds ramps by which colours touch (1.53.0)
- because: work queue, item 10. By hue and chroma alone the next step was right in 58% of cases on drawn sprites with known ramps: gold stepped into skin, a red robe too.
- files: skills/pixelwright/scripts/pxw.py (`colour_touches`, `touch_step`, `_swap_shade`), tests/test_make.py, pixelwright-make SKILL.md and references/recipe.md, version fields
- **Output changes** for `swap --step` without `--palette`: colours that border on each other in the sprite count as one ramp, and a step is taken only when the way back leads to the same colour. 94% right on 200 sprites not used for tuning. The ends of ramps stay, so fewer pixels change. A folder's frames share one set of steps. The output lists them as `steps`. `--by colour` gives the old result.
- pixelwright-make names the order for `dirs --names` when the figures of a 3 x 3 sheet face the centre.
- Measured and dropped: colours and mood from a reference picture (item 7), clean-edge rotation (item 9). Numbers: ai-docs/notes/2026-12-25-mood-measured.md, 2026-12-25-rotation-measured.md and 2026-12-25-touching-ramps-measured.md.

### C-20261225-11 · 2026-12-25 · `hextile`: hexagon tiles exact to the pixel (1.52.0)
- because: work queue, item 6. A hexagon drawn as a polygon leaves 0.6 to 2.4% of the plane uncovered, and a texture cut into one shows its outline.
- files: skills/pixelwright/scripts/pxw.py (`cmd_hextile`, `hex_mask`, `hex_ground`, `hex_lay`, `hex_check`), tests/test_make.py (TestHexTile), pixelwright-make SKILL.md and references/recipe.md (Hexagon tiles), README.md, version fields
- Pointy or flat topped, any even size; the ground is joined where the texture differs least, in its own colours. `--check` tests a finished tile. Of 240 tiles cut straight from six textures the check calls a seam on 52%, of those made here on 3%. It looks only along the outline, so rows that cannot meet break unseen inside the tile; the recipe names the spacings that fit. No existing command changes its output.

### C-20261225-10 · 2026-12-25 · `uikit`: one template cuts every interface sheet of a layout (1.51.0)
- because: work queue, item 5. `nineslice` checks one panel and `items` needs an even grid, so a sheet of panels, buttons and icons had to be cut by hand for every skin.
- files: skills/pixelwright/scripts/pxw.py (`cmd_uikit`, `_kit_template`, `_kit_propose`, `_kit_look`), tests/test_make.py (TestUIKit), pixelwright-make SKILL.md and references/recipe.md (UI kits), README.md, version fields
- Shapes go whole to the rectangle that holds most of them, states of a part share one canvas, and `kit.json` holds rectangle, offset and margins for the engine. It fails on empty parts, joined or loose shapes, too much overhang and uneven states, and hints at states that look alike. `--propose` writes a first template from a sheet.
- Measured on 5 generated sheets, three styles of one 16-part layout: a plain cut slices through 2 to 6 parts on every sheet, `uikit` through none. Numbers: ai-docs/notes/2026-12-25-ui-kit-measured.md. No existing command changes its output.

### C-20261225-9 · 2026-12-25 · `halo`, `tilecheck` and `tilevary --keep-colours` (1.50.1)
- because: three known faults (work queue, item 4). `halo` missed an even rim two pixels wide, `tilecheck` called a seam on almost flat tiles that wrap, and a tile repainted by a real edit model brought a slightly different ground with it.
- files: skills/pixelwright/scripts/pxw.py (`halo_check`, `_wide_halo_hits`, `tile_faults`, `_seam_shows`, `cmd_tilevary`, `_repainted`), tests/test_make.py, pixelwright-make references/recipe.md, version fields
- **Output changes.** `halo` reports `rim_px` (1 or 2; 0 without a halo) and `--fix` takes both layers of a wide rim; results for one pixel stay. On 351 cut-outs with a 2 px rim it finds 94% (0.4% before) and blames 4.3% of clean ones (4.0% before).
- **Output changes.** `tilecheck` and `tilevary` list `seam` only for 3 or more changed pixels side by side or a step unusual for that tile. Speckled flat tiles that wrap: 14 to 33% called a seam before, 3 to 7% now.
- **Output changes.** `tilevary --from --keep-colours` takes only what was really repainted: 10 to 46 pixels of a 32 px tile instead of all 1,024. Numbers: ai-docs/notes/2026-12-25-leftovers-measured.md.

### C-20261225-8 · 2026-12-25 · `snap` reads grids that bend or drift (1.50.0)
- because: with 1.49.1 one in five warped enlargements came back at the right size and none of the warped and blurred ones (work queue, item 3). The detectors added up all rows, and rows shifted against each other cancel out.
- files: skills/pixelwright/scripts/pxw.py (`bent_grid`, `_bent_wins`, `snap_auto`; the old route is `snap_even`), tests/test_make.py (TestBent), pixelwright-make SKILL.md and references/recipe.md, version fields
- **Output changes** where lines that wave or drift explain a picture clearly better than the even grid: the picture is pulled straight first, with `pitch_source` and `grid` `"bent"`. Every other result stays byte for byte, and `--scale`, `--elastic on` or `off` and `--detector coherence` skip the look. `snap` takes about twice as long.
- Measured, exact size before and after: warp 20% and 89%, warped blur 0% and 84%, drift 27% and 70%; all 43 kinds of damage 80.8% and 87.6%, on a second set 75.3% and 83.2%, with 6 of 6,794 images lost. No change in 608 native crops, 1,473 crops of paintings and 264 sheets of native sprites. One of 12 raw renders changed, for the better. Lines that wave and drift at once stay weak on sparse drawings. Numbers: ai-docs/notes/2026-12-25-bent-grids-measured.md.

### C-20261225-7 · 2026-12-25 · `snap` reads plain drawings after a smooth enlargement (1.49.1)
- because: with 1.48.2 only 49 to 73% of simple drawn sprites came back at their size after a smooth enlargement (work queue, item 2). Few edges say little about their spacing.
- files: skills/pixelwright/scripts/pxw.py (`refit_size`, `snap_auto`), tests/test_make.py (TestRefit), pixelwright-make SKILL.md and references/recipe.md, version fields
- **Output changes** for whole pictures that were enlarged smoothly: `snap` first tries every size, enlarges its cell centres again and compares. A clear answer on both axes wins, with `pitch_source: "refit"`. Crops, hard cells, native sprites and paintings go the old way. When the first detector already has the same size, its result stays.
- Measured, exact size before and after: 900 drawn sprites 49 to 73% and 99.7 to 100%; the 43 kinds of damage 70.0% and 80.8%, on a second set 69.1% and 75.3%, none lost. No size found in 1,885 crops of native art and paintings; 12 raw renders as before. Numbers: ai-docs/notes/2026-12-25-plain-enlarged-measured.md.

### C-20261225-6 · 2026-12-25 · `rendersheet`: a 3D model's renders to one pixel art sheet (1.49.0)
- because: user request; R-20261225-1. `pixelize` takes one image, so eight facings of one tank came out with eight sizes and 110 colours.
- files: skills/pixelwright/scripts/pxw.py (`cmd_rendersheet`, `reduce_render`, `sheet_palette`, `part_colour_error`; `_auto_outline` takes a floor, default unchanged), tests/test_make.py (RenderSheet), pixelwright-make references/from-3d.md (new) and SKILL.md, hub SKILL.md (route, one trigger phrase), evals/evals.json (trigger case), LEARNINGS.md (L-112), version fields
- Reads the folder polywright 1.4.0's `pw.py directions` writes, or one from any renderer. Sheets for the sprite, shadow, team mask and normals share facings and frames. No existing command changes its output.

### C-20261225-5 · 2026-12-25 · `snap` leaves finished sprites alone (1.48.2)
- because: with its defaults `snap` returned 10 of 12 finished sprites at about half size (work queue, item 1). No grid was found, and the run-length fallback of 0.41.0 took the commonest run of one colour, 2 px, for the pitch. The two grid detectors misread plain drawings at their own size as well.
- files: skills/pixelwright/scripts/pxw.py (`one_px_detail`, `snap_auto`, `snap_with_fallback`), tests/test_make.py, pixelwright-make SKILL.md, version fields
- **Output changes** for images with detail one pixel wide, which an enlargement cannot have: thin lines and corners one pixel apart. They come back as they are, with the two shares as `one_px`. A grid that explains the whole picture still wins, because strong JPEG and WebP leave such marks too. The fallback also no longer takes runs under 3 px.
- Measured, right size before and after: 12 finished sprites 2 and 12; 102 finished and drawn sprites 49% and 99%; 56 crops of other pixel art, not used for tuning, 27% and 98%. The 43 kinds of damage: 70.0% both times on the first set, 69.2% and 69.1% on the second. 12 raw renders as before.

### C-20261225-4 · 2026-12-25 · `snap` finds the grid behind a few big shapes (1.48.1)
- because: a simple 48 px sprite, enlarged 6.4 times and compressed, came back as 6 x 6 cells. The distance between its shapes repeats more strongly than its pixels, that spacing won the search, and the limit of 12 cells then threw it away without a second look.
- files: skills/pixelwright/scripts/pxw.py (`snap_auto`), tests/test_make.py, LEARNINGS.md (L-111, second case), version fields
- **Output changes** only where the best spacing leaves under 12 cells and those cells hold drawings: `snap` now looks again among finer ones and takes a clear grid from 3 px a cell up. Below that a native sprite's own rhythm passes too.
- Measured on 900 smooth enlargements of simple drawn sprites: exact size 64% to 73% at 32 px, 46% to 60% at 48 px, 35% to 49% at 64 px. The 2,924 benchmark images score as before, 12 raw renders and 254 pictures without a grid too; one of 570 small crops of paintings is newly misread.

### C-20261225-3 · 2026-12-25 · `palette --reduce cluster`: fewer colours, nearer to the source (1.48.0)
- because: Retro Diffusion's colour reducer page claims that weighting hue keeps small accents. Measured on our sprites, the default median cut was the weakest of the ways tried.
- files: skills/pixelwright/scripts/pxw.py (`cluster_reduce`, `reduce_colours`), tests/test_make.py, pixelwright-make SKILL.md and references/recipe.md, version fields
- Measured on 68 sprites and crops at 16 colours: mean colour error 3.0 (median), 1.8 (merge), 1.3 (cluster); pixels clearly off 10.4%, 8.3%, 3.6%; pixels whose hue moved 3.8%, 6.6%, 2.8%. `merge` keeps the most tiny accents. Numbers: ai-docs/notes/2026-12-25-colour-reducers-measured.md.
- The default stays `median`, so every existing sprite is byte-identical. A recipe with an unknown `reduce` now stops with an error; it used to fall back to median cut without a word.
- Ruled out: matching a whole palette so that light steps between touching colours survive. It saves steps (12.4% lost against 6.9% on PICO-8) but recolours: brown hair turned crimson, a green goblin yellow.

### C-20261225-2 · 2026-12-25 · `bg` clears a painted transparency checkerboard (1.47.0)
- because: image models without real transparency paint the grey and white squares. `bg` knew one background colour, so on squares further apart than its tolerance it left one of the two greys. The idea came from a model comparison picture in Retro Diffusion's RD Flow 64 report.
- files: skills/pixelwright/scripts/pxw.py (`painted_checker`, `_checker_near`, `remove_background`), tests/test_make.py (TestPaintedChecker), skills/pixelwright/references/transparent-assets.md, references/recipe.md, version fields
- **Output changes** only where two neutral greys take turns along the border, 10 to 100 steps of lightness apart: `bg` with an automatic colour, and the background step of `make` and `items`. The summary then has `checkerboard`. Nothing in 1,500 pictures without such a board was taken for one.
- Measured on 68 sprites over six drawn boards: overlap with the true outline goes from 0.39 to 0.98 on strong squares, 0.54 to 0.93 with blur and JPEG, and 0.88 to 0.99 on dark ones, where the wide tolerance ate black outlines. Eight pictures from a local model come out clean when the board is cut on the full-size render; snapped first, a white ghost with a thin outline lost its body.
- Numbers: ai-docs/notes/2026-12-25-painted-checkerboard-measured.md.

### C-20261225-1 · 2026-12-25 · `snap` takes the middle of a cell in a smooth enlargement (1.46.1)
- because: R-20261224-1. On the same exact grids Pixel Art Fixer's colours lay nearer the original. Colours blend across a smooth enlargement, and the commonest colour of a cell's inner 60% was often such a blend.
- files: skills/pixelwright/scripts/pxw.py (`snap_grid`, `snap_auto`), tests/test_make.py, references/recipe.md, RESEARCH.md, version fields
- **Output changes** only for results that say `pitch_source: "spectrum"` with an even grid (new in 1.46.0): each cell is the median of its inner 30%. Walked grids and everything the first detector finds are byte-identical.
- Measured on 1,028 exact grids: colour difference 2.6 before, 1.5 now, 2.0 for Pixel Art Fixer. After locking to the right palette, wrong pixels fall from 13.2% to 11.0%.

### C-20261224-6 · 2026-12-24 · `snap` finds the grid of blurred, compressed and wide upscales (1.46.0)
- because: R-20261224-1. On 1,204 damaged upscales with a known answer `snap` found the exact native size of 27%; a clean 4x or 6x enlargement of a 192 px wide sheet already read as 2x, because the scale search moves in steps of 1%.
- files: skills/pixelwright/scripts/pxw.py (`pitch_grid`, `snap_auto`, `_grid_cuts`; `snap`, `make` and `items` use them), tests/test_make.py (TestPitchSpectrum), pixelwright-make SKILL.md and references/recipe.md, README.md, RESEARCH.md, version fields
- **Output changes** where the new detector sees a clear grid and disagrees with the old one on the native size; the summary then says `pitch_source: "spectrum"`. Everything else is byte-identical. `--detector coherence` (recipe `snap.detector`) gives the old result.
- Measured: 85.4% exact on images never tuned on, against 88.1% for the best open fixer. Of 12 raw model renders 5 changed, 4 for the better and 1 slightly worse. Of 254 images without a grid, 253 stay as they were. A 1024 px render takes about 0.7 s longer. Numbers: ai-docs/notes/2026-12-24-grid-finders-measured.md.
- Still weak: a grid bent like a warped photo and blocks of uneven size.
- `review` lost saves that arrived in a burst: its server let five connections wait and reset the rest (294 of 750 lost at 150 at a time, now none).

### C-20261224-5 · 2026-12-24 · `items`: one generated sheet of things to a sprite each (1.45.0)
- because: gap 5 of ai-docs/notes/2026-12-24-retro-diffusion-public-posts-harvest.md. `anim --sheet` cuts frames of one subject and `dirs` views of one; nothing cut a sheet of different things.
- files: skills/pixelwright/scripts/pxw.py (`item_cells`, `items_alike`, `cmd_items`), tests/test_make.py (TestItems), pixelwright-make SKILL.md and references/recipe.md, README.md, version fields
- Measured on eight generated 4x4 sheets: one snap for the sheet gives one pixel size; snapping each cut cell is more than 10% off it for 67 of 128 items. Keeping shapes whole recovers every item at any offset tried, a gutter cut 50% and an equal split 32% at the largest. Numbers: ai-docs/notes/2026-12-24-item-sheets-measured.md.
- `halo --fix` exits 1 when the sprite it wrote still carries the halo (a rim two pixels thick in places); in 1.44.0 it always exited 0.
- No lone-pixel clean-up here: at this size it closed a key's eye, blackened a crown's tips and removed a melon's seeds.

### C-20261224-4 · 2026-12-24 · `halo` and `motion`: two checking views; where part masks come from (1.44.0)
- because: gaps 3 and 4 of ai-docs/notes/2026-12-24-retro-diffusion-public-posts-harvest.md. `bg` counts fringe pixels only while it cuts, and no command showed where a strip moves.
- files: skills/pixelwright/scripts/pxw.py (`halo_check`, `cmd_halo`, `cmd_motion`; `_clip_frames` taken out of `cmd_loopcheck`, same frames), tests/test_make.py (TestHalo, TestMotion), pixelwright-make SKILL.md and references/recipe.md, README.md, version fields
- `halo`, measured on 86 clean sprites and blended edges of five colours: no clean sprite blamed (highest 0.15, limit 0.2), every soft-render halo found and its colour named. `--fix` brings the silhouette from 0.951 to 0.967 of the true one; a second pass makes it worse.
- Masks for `layers`: the layered image model never put a held weapon on its own layer (4 runs on 3 pictures, about 3 minutes each). SAM 3.1 with a rough box does, in about a second; the tool lives in comfyui-gen because this script makes no network calls. Numbers: ai-docs/notes/2026-12-24-part-masks-and-views.md.

### C-20261224-3 · 2026-12-24 · `tilecheck`, `tilevary`, `tilelay`: a family of ground tiles instead of one (1.43.0)
- because: gaps 1 and 2 of ai-docs/notes/2026-12-24-retro-diffusion-public-posts-harvest.md. One tile shows its grid however clean the seam, and `tile` reported the seam only. Product idea from public posts, written fresh.
- files: skills/pixelwright/scripts/pxw.py (`tile_faults`, `family_check`, `tile_variants`, `lay_tiles`, three commands), tests/test_make.py (TestTileFamily), tests/check_skills.py, pixelwright-make SKILL.md and references/recipe.md, README.md, version fields
- Measured on 34 hand-made ground tiles, 14 to set the limits and 20 held out: four variants bring the repeat from 1.0 to about 0.47. The family gate passed 52 of 52 good variants; a seam limit alone refused 8 of them and passed most planted faults. Numbers: ai-docs/notes/2026-12-24-tile-families-measured.md.
- The recipe said to fade a variant in by ordered dither. Measured, that joins worst (step over the inside step 1.61, against 1.57 for a plain paste and 1.18 for the least-difference cut) and adds the most lone pixels, so the advice is gone.
- Ruled out: ragged pixel patches of one tile (they repeat least, 0.17, but break stones and bricks and need a baked ground), and whole patches of one variant (0.66, worse than no equal neighbours).
- Two test classes stood below `unittest.main()` in tests/test_make.py and had never run; they pass, and the structure check now refuses that.

### C-20261224-2 · 2026-12-24 · `layers` cuts a still into parts, `aseprite --layer` writes several layers (1.42.0)
- because: user request (harvest of the Retro Diffusion Studio v2 launch email, a product idea only, no code seen). No command wrote more than one layer or filled what a cut-out part hides: `limbcut` only judges a cut, and the fills in `frames` stay inside an animation.
- files: skills/pixelwright/scripts/pxw.py (`cmd_layers`, `split_layers`, `_grow_under`, `write_aseprite`, `read_aseprite`, `cmd_aseprite`), tests/test_pxw.py, skills/pixelwright-make/SKILL.md (Hand-offs), README.md, version fields
- Measured on a code-drawn figure whose arm moves 3 px: 12 empty pixels in the body without the fill, 0 with it. The fill uses the layer's own colours only and never lies under a see-through pixel, so the stack equals the still. Checked in Aseprite 1.3.18.7: flattened equal, each layer equal, no hole after the move.
- A file with one layer is byte-identical to 1.41.2. The summary of a file now lists its layers.

### C-20261224-1 · 2026-12-24 · README: an Aseprite section and the true command count (no version change)
- because: user request. `aseprite` and `touchup` were half a line in a list and a table cell, and the README said 56 commands where 1.41.2 has 82.
- files: README.md; the wiki's new Aseprite page, checked by ai-docs/notes/2026-12-24-wiki-verify-aseprite.py

### C-20261223-1 · 2026-12-23 · a caller's list stays whole: ffmpeg gets no standard input (1.41.2)
- because: ffmpeg reads key presses from the input it inherits. In a shell loop such as `while read f; do ... "$f"; done` it took file names out of the list (of five names two were left), and a `q` in there ended a file early with exit code 0; 1,004 of 4,000 frames of a video were read.
- files: skills/pixelwright/scripts/pxw.py, skills/pixelwright/scripts/pxfind.py, tests/test_child_stdin.py, version fields

### C-20261222-9 · 2026-12-22 · `review`: a damaged picks.json is kept and reported (1.41.1)
- because: a cut-off picks file was read as "no picks yet", and the next click saved over it. Saves that arrived together dropped picks: 40 at once on top of 5 old ones left 30.
- files: skills/pixelwright/scripts/pxw.py (load_picks, save_picks, review_page, cmd_review), skills/pixelwright-animate/SKILL.md, tests/test_pxw.py, .claude-plugin/plugin.json
- The first save moves a damaged file to `picks.json.damaged-<time>` and starts a new one; the page and the terminal name the kept file. A file that cannot be read or written right now stays as it is, and the page asks to click again. Saves take turns, so the same 40 leave all 45 picks.

### C-20261222-8 · 2026-12-22 · an option value may start with a minus on every Python (1.41.0)
- because: Python before 3.14 refused `stack --shift -1,-1` and `--offset -2,0` with "expected one argument": argparse took anything after a minus for an option unless it was a plain number. On 3.14 the same command ran.
- files: skills/pixelwright/scripts/pxw.py (`_Parser`), tests/test_make.py, version fields

### C-20261222-7 · 2026-12-22 · `crop`: recipe floor checked, haze told from a glow (1.41.0)
- because: an independent check of C-20261222-4. A recipe with `"floor": "16"` or `null` ended in a traceback, a real soft glow was reported as stray pixels, and a picture with nothing above alpha 15 cropped without a word.
- files: skills/pixelwright/scripts/pxw.py (tight_crop, _grow_into, _reaches_too_far), skills/pixelwright-make/references/recipe.md, tests/test_make.py
- A wrong floor gives one clear error. Faint pixels that reach much further than a glow fades are named as possible haze, with both readings; `faint` marks an all-faint picture. Without `--floor` the files are byte-identical.

### C-20261222-6 · 2026-12-22 · `arc` and `isoorder`: faults found by an independent check (1.41.0)
- because: `arc` with `discharge` and one colour, and `buildup` or `assemble` with a `discharge` that is no list, ended in a traceback; `perfect: false` was ignored with `discharge`; a `jag` of about 7 or more could loop forever.
- files: skills/pixelwright/scripts/pxw.py (`_arc_path`, `_arc_discharge`, `_shift_starts`, isoorder help), effects.md, blocks.md, tests/test_pxw.py, tests/test_make.py
- 1,728 of 1,728 frames are byte-identical to 1.40.1 for `jag` up to 6.5. `isoorder`'s help now says that identical boxes exit 0 with an arbitrary order, so a script must read `no_order` too, and effects.md says when a discharge needs `fxcheck --wisps 0.15`.

### C-20261222-2 · 2026-12-22 · shading order and fourteen materials (1.41.0)
- because: R-20261222-1. The make skill had no order for shading an item and rules for three materials only.
- files: skills/pixelwright-make/references/materials.md (new), pixelwright-make SKILL.md, references/recipe.md, RESEARCH.md
- Nine steps from outline to clean-up, and what each material changes and how its hue moves from dark to light. After Matthieu Rappeneau's tutorial cards (https://www.artstation.com/rappenem): method only, in our own words. Whether an agent draws better sprites with it is not measured.

### C-20261222-5 · 2026-12-22 · `doctor` and the help answer without numpy and Pillow, and the help explains all commands (1.40.1)
- because: `pxw.py doctor` is the first command to run and is meant to name missing packages. On a computer without numpy it ended in a traceback: a table built while the file loads used numpy (the flow effect). `find` and `tech` had the same fault.
- files: skills/pixelwright/scripts/pxw.py, pxfind.py, pxtech.py, tests/test_pxw.py (TestBare), .claude-plugin/plugin.json
- 24 commands, among them `make`, `snap`, `bg` and `frames`, had no line in `--help`. A test now fails when a command has none.

### C-20261222-4 · 2026-12-22 · `crop --floor`: near-invisible pixels no longer widen the box (1.40.0)
- because: R-20261222-2
- files: skills/pixelwright/scripts/pxw.py (tight_crop), skills/pixelwright-make/references/recipe.md, skills/pixelwright/references/transparent-assets.md, tests/test_make.py, RESEARCH.md, version fields

### C-20261222-3 · 2026-12-22 · `isoorder`: draw order for isometric boxes and items (1.40.0)
- because: a life sim's bunk bed, desk and court were painted in the wrong order (https://www.theluckystrike.co.uk/writing/marks-place; idea only, written fresh).
- New `isoorder PARTS.json [--items] [--tile 64x32] [--rise 32] [--rot 0-3|all] [--out S.png]`: back-to-front order per quarter turn between parts that share pixels, parts with no right order, pixels wrong against a depth test. Exit 1 when any pixel is wrong.
- files: pxw.py (iso_relation, iso_sequence, _iso_layers, _iso_paint, cmd_isoorder, parser), tests/test_make.py (TestIsoOrder), pixelwright-make references/blocks.md and SKILL.md, pixelwright SKILL.md, README.md

### C-20261222-1 · 2026-12-22 · `arc` can play a single discharge (1.40.0)
- because: Matthieu Rappeneau's electricity tutorial card (https://www.artstation.com/rappenem) shows a spark in beats. A plain `arc` is full length on every lit frame, so one spark never flashed, broke up or faded (`fxcheck --wisps 0.15`: 0 of 20 before, 20 of 20 after, held-out gaps the same).
- files: pxw.py (`discharge`, `_arc_path`, `_arc_discharge`; buildup and assemble shift it), effects.md, tests/test_pxw.py

### C-20261221-1 · 2026-12-21 · 1.39.1: learnings consolidation, their rules moved into the references
- because: the audit counted 27 active lessons over a limit of 25, and six more had no id, so no count saw them. Most were already a command, a gate or a reference line; the rest sat where nobody drawing a track would read them.
- 33 active lessons to 2. New lines in effects.md (spill size, core tint, near-black openings, soft edges, cloth, dark openings, odd construction shapes, parallel eaves), transparent-assets.md (feet and leg gaps, loose pixels, lying figures, flat white), recipe.md (autotile variants).
- L-110 `every-gate-passed` keeps what ten of them share. The second L-086 is now L-103; the entries without an id are L-104 to L-109.
- files: LEARNINGS.md, LEARNINGS-ARCHIVE.md, effects.md, transparent-assets.md, recipe.md, plugin.json, pxw.py (VERSION only)

### C-20261218-1 · 2026-12-18 · 1.39.0: `neonrain`; `find` reads videos
- because: harvest item pixelart-neon-rain. A wallpaper loop has rain in every colour of its lights falling into pools of horizontal colour dashes; the earlier pass closed it as covered by `rain`, which makes one faint shade and no pool (moving-pixel measure: rain 1 colour vs 62 in the piece). `neonrain` matched the piece on held-out frames (dash median 4 vs 4, streak median 2 vs 2, rain and pool share all colours) and a real-over-ours strip. `find` skipped every video in the folder: 6 of 22 mp4s were pixel art (harvestwright L-091).
- files: pxw.py (neonrain, neon_palette, neonrain_frames, neon_stats), pxfind.py (VIDEO_EXTS, video_frames, `videos` list), SKILL.md, tests/test_pxw.py, tests/test_pxfind.py, plugin.json

### C-20261217-42 · 2026-12-17 · 1.38.1: BiRefNet v2 measured against v1 in transparent-assets
- because: harvest item comfy-org-birefnet-v2 (L `birefnet-v2-keeps-strands`): v2 cut sprite edges 4x cleaner and kept hair and fur strands v1 dropped; licence is Meta's DINOv3 License, so it is documented, not made the default.
- files: skills/pixelwright/references/transparent-assets.md, LEARNINGS.md, plugin.json, pxw.py (VERSION only)

### C-20261217-41 · 2026-12-17 · Effects catalog 32 to 45, every GIF at 512 px (no packaged file changed)
- because: user request (show the 1.37/1.38 animations in the gallery, README and recipes, high resolution and frame rate).
- `.github/make_effects.py` `main4()` draws fourteen new scenes (moon spin, crystal flow, rapids foam, lightning, dissolve, block wipe, day to night, glint scan with a mirror, bent smoke plume, stipple spirit, bokeh, wheat sway, snow wobble, glitch split) as 24-frame loops at 50 ms (the moon: 48 frames at 60 ms); `MIN_SIDE` 384 to 512, so every catalog GIF was rebuilt larger.
- Contact sheet caught: the moon's region must be a disc mask (a rect made the whole square the ball), its outline must sit outside the ball (a painted rim turned with the surface), and the lightning flash must skip the hills (a full-frame flash flattened them).
- README gains three rows of the new loops; wiki Effects-Catalog sections 32 to 45, Gallery "New in 1.37 and 1.38", Recipes "A living scene from one still" (wiki commit f4af4e8).
- files: .github/make_effects.py, README.md

### C-20261217-40 · 2026-12-17 · 1.38.0: eleven motion effects from the wallpaper study; `snow --wobble`, `glitch --split`
- because: harvest items pixelart-rapids, -lightning, -dissolve, -block-wipe, -relight, -reflection-shimmer, -scan-glint, -smoke-billow, -stipple, -bokeh, -snow-wobble, -glitch-split (local folder, motion sheets; rapids seen by Mark). Each was compared with the nearest existing effect first: `rain` already covers rain streaks (no build), `flash` and `strike` are hit timing, not lightning.
- `foam` (rapids): measured on the real loop at native size, tuned on the left half, checked on the right: foam 15.4% of water vs 13.6% real, change per frame 9.3% vs 7.9%; a random sparkle at the same share changes 13.3%. A first version drew dashes along the flow; the contact sheet showed the real dashes lie across it, so `streak` was added.
- measured the same way (native frames, moving region, tuned left half, held-out right half, [change per frame, share off frame 0]): `stipple` [0.180, 0.165] vs real [0.201, 0.185] (twinkle 0); `mirror` shimmer [0.150, 0.141] vs [0.134, 0.176] (still reflection 0); `glint` `scan` error 0.082 vs diagonal 0.129; `billow` `spine` error 0.103 vs puffs 0.21 (rising clumps alone 0.207, hence `spine`). `wipe`, `bolt`, `dissolve`, `relight`, `bokeh`, `snow --wobble`, `glitch --split` have tests and a contact sheet but no real-piece measure (no clean piece found again; the piece first used for `wipe` turned out to be a sun disc growing, so its number was dropped).
- `bolt`, `dissolve`, `wipe`, `relight`, `mirror`, `billow` (with `spine` for a standing plume), `stipple`, `bokeh`; `glint` `scan` (level band). `relight` does not snap to the still's colours: a first version merged the scene into its darkest colour (seen on the contact sheet); gates allow its shades.
- `sway` (harvest item pixelart-wind-sway, found on the full grid of animated pieces this session): wind through a field; held-out half of a wheat field error 0.075 vs 0.443 for `bend` swung back and forth (tuned amp 3, wavelength 48, power 1, loop 6).
- `snow --wobble N` (side sway, two swings a loop, still loops) and `glitch --split N` (red right, blue left on glitch frames; adds colours, so only on request). Both default off: earlier output is byte-identical.
- files: pxw.py, pixelwright-animate/references/effects.md, plugin.json, tests/test_pxw.py (TestWallpaperMotion, TestWobbleSplit).
### C-20261217-39 · 2026-12-17 · 1.37.0: `spin` and `flow` effects; `tech --sheets` to look at every animated piece
- because: harvest items pixelart-sphere-spin, pixelart-lava-flow and pixelart-motion-sheets (local folder). The first pass over the wallpaper corpus measured numbers only and missed a spinning moon, a turning galaxy and lava-lamp crystals that Mark pointed out; per-frame measures cannot see motion.
- `spin`: a ball turns on its vertical axis; front unwrapped by longitude, far side mirrored, loops in one turn. Against true sphere renders (held-out seeds): 72.6% of ball pixels right, vs 16.7% for `scroll` and 15.3% for a still.
- `flow`: lava-lamp blobs inside a region from crossing travelling waves plus the painted value, cut into the region's own colours with a light 4x4 dither; outline and highlight stay. Held-out crystal: 31.3% of pixels change per eighth of a loop vs 35.2% in the real piece (before: none).
- `tech --sheets DIR`: contact sheets of every animated source, 4 frames and a red map of every pixel that moves; `animated_sources` in the aggregate. A tilted disc turning (a galaxy) is `rotate` with `plane` (effects.md now says so).
- files: pxw.py (fx_spin, fx_flow, VERSION), pxtech.py, pixelwright-animate/references/effects.md, plugin.json, tests/test_pxw.py.
### C-20261217-38 · 2026-12-17 · 1.36.0: `tech` measures hue shift per ramp step
- because: harvest item pixelart-hue-step (local folder). artwright-pixel says ramps hue-shift "up to about 20 degrees a step", and `tech` grouped colours into 30-degree families, so it could not test that. Harvest note: ai-docs/notes/2026-12-17-pixelart-techniques-harvest.md.
- each coloured palette entry is linked to its nearest darker neighbour (hue, value, saturation; within 60 degrees); `hue_step` per picture gives the median step, the largest and the share over 20 degrees; the aggregate reports both medians. On 108 wallpaper pieces split in two halves: median step 6.2 and 6.8 degrees, 14.8% and 16.7% of steps over 20.
- files: pxtech.py, pxw.py (VERSION), plugin.json, tests/test_pxw.py (test_tech_hue_step).
### C-20261217-37 · 2026-12-17 · 1.35.0: `tech` counts sources, sets non-pixel pictures aside, finds selout
- because: the first `tech` run over a 168-file wallpaper folder (405 study frames) gave best-example lists filled with frames of one GIF, a 1-colour blank frame as the "tight palette" pick, a greyscale photo as the top anti-aliasing example, and selout once in 495 images. Harvest note: ai-docs/notes/2026-12-17-pixelart-techniques-harvest.md.
- medians and best examples now count each source picture once (frames `name.fNNN.native.png` share a source); pictures with over 256 colours are set aside and counted (`suspect_sources`); the tight-palette list needs 4+ colours; selout is an edge that is darker than the fill inside it and within 30 degrees of its hue (`same_hue_darker`), so a lighter lit side no longer hides it; empty foregrounds no longer warn.
- files: pxtech.py, pxw.py (VERSION), plugin.json, tests/test_pxw.py (test_tech_selout_and_sources).
### C-20261217-36 · 2026-12-17 · 1.34.0: `carve --bevel`, `--strip-outline`, overhang colour fix; denser 3D examples
- because: danielwh2/sprite-stacking rescan (harvest 2026-12-17). Measured on five ground-truth shapes (technique-harvest tests/sprite-stacking/measure2.py): carve now paints a voxel only from a view that can see it, so a footing under an eave no longer takes the roof colour (correct surface colour: lamp 0.872 -> 1.0, balloon 0.955 -> 1.0, others unchanged); `--strip-outline` makes outlined views carve exactly like clean ones on all five (without it the model comes out one voxel too big each way); `--bevel 1` removes only box corners (car 36 voxels, IoU 0.993).
- changed: pxw.py carve (`--bevel N`, `--strip-outline [JUMP]`, occlusion-aware painting), pixelwright-make SKILL.md, wiki catalog GIFs sprite-stack and carve-stack rebuilt denser (cottage 36 px x 34 slices, tower 40 px views, 48 angles) by .github/make_effects.py.
- tests: test_carve_overhang_hides_footing_from_top, test_carve_bevel_cuts_box_corners_but_keeps_walls_and_a_thin_antenna, test_carve_strip_outline_drops_dark_border_not_dark_solid.

### C-20261217-35 · 2026-12-17 · 1.33.1: `find` 1x route tightened; report JSON fixed
- because: the full wallpaper run (photowright 0.31.1) showed the 1x route passing ink drawings, comics and flags, and the report crashed on numpy bools.
- 1x art needs a long edge of 512 px or less, edge hardness 0.85+ and 64 or fewer colours for full score; scores are plain floats.
- files: pxfind.py, pxw.py (VERSION), plugin.json.

### C-20261217-34 · 2026-12-17 · 1.33.0: `find` (pixel art in a folder, study copies at native size) and `tech` (techniques read off finished art)
- because: user request: pixel art sorted out of a wallpaper folder for a later technique harvest; photowright got the sorter (`pixelart`), pixelwright the study side.
- New `find PATHS [--threshold 0.75] [--study DIR] [--move-to DIR --apply] [--report R]` (pxfind.py): the photowright detector (calibrated on 600 real wallpapers: hits 0.82-1.0, best false positive 0.66) plus `--study`, which snaps hits to native pixels with `snap_with_fallback`. New `tech PATHS [--json J] [--md M]` (pxtech.py): palette and 90% cover, hue-family ramps with hue shift toward yellow in the lights, outline style (single dark vs selout), checkerboard dither share, AA share, cluster size and orphans, value contrast; aggregate with best examples per technique.
- files: pxfind.py, pxtech.py, pxw.py (find/tech delegates, help, VERSION), tests/test_pxw.py (FindTechTest), skills/pixelwright/SKILL.md, plugin.json.

### C-20261215-34 · 2026-12-15 · palette `shift`: the areas whose hue a palette snap moves (1.32.0)
- `palette` and make's `steps.palette` report `shift` (`mean_de`, `l_p5`, `hue_areas`, `areas`). `palette --hue-gate` and the recipe `hue_gate` add the gate `hue_kept`. Reason: R-20261215-1. A mean distance hid a lamp pool that went grey. Images are unchanged.

### C-20261215-33 · 2026-12-15 · 1.32.0: `touchup` (a human's hand edit read back as rules)
- because: user request (harvest touchup); an independent re-run found that the alignment shift dropped agent pixels it pushed off the canvas, so edge strays went uncounted (1 of 4 on a held-out sprite with edge strays).
- New `touchup AGENT HUMAN [--shift 2] [--top 8] [--diff D]`: aligns (mirror, shift), sorts changed pixels into removed, added and recoloured, lists colour swaps, orphans cleared, rim share and regions. Pixels the alignment shifts out of frame count in the alignment score, as `removed`, as `orphans_cleared` when lone, and are reported as `off_canvas`.
- files: pxw.py (touchup_report, cmd_touchup, parser, VERSION), tests/test_make.py (TouchupTest), skills/pixelwright-make (SKILL.md, references/recipe.md), RESEARCH.md, plugin.json.

### C-20261214-32 · 2026-12-14 · 1.31.0: `snow` (snow seen only in the lamp light)
- because: harvest 1yko42b (r/PixelArt "Time on pause"), measured from the video at its art size (6.8 screen px per art pixel, 158x198): flakes are 1 px, change every frame at 30 fps, fall straight down (most 2-3 px per 4 frames, a thinner fast group 5-8), 94.6% sit inside the two lamp light volumes, and they are lifted far more near the lamp (98.4 vs 42.7 luminance in strong vs weak light). pixelwright had rain and twinkle but no snow and nothing that hides particles outside a light. Written fresh; no art from the post.
- New `snow OUTDIR --bg SCENE [--light x,y,spread,reach,width ...|--mask PNG] [--flakes 120] [--speed 0.6] [--layers 2] [--lift 0.8] [--falloff 1.5] [--floor 0.05] [--drift 0]`: `light_map`, `snow_frames`; flakes wrap through the lit rows only, the loop is checked, the JSON reports `shown_in_light` and `lift_light_corr`; no visible flake fails the run; `--drift` counts width crossings per loop so the loop still closes (independent check findings).
- Measured with one script on the source's own scene: share of flakes inside the light 1.0 (source 0.946, `rain --adapt` 0.594); lift strong/weak light 102.7/39.3 (source 98.4/42.7, rain 21.3/23.2). Held-out scene drawn in code: 1.0 and 102.9/40.0 (rain 0.572, 21.7/20.8).
- files: pxw.py (light_map, snow_frames, cmd_snow, parser, VERSION), tests/test_pxw.py (TestSnow), skills/pixelwright-animate/references/effects.md (Weather), skills/pixelwright/SKILL.md (command list), README.md (effects gallery), plugin.json; wiki: Effects Catalog 31, Gallery, Recipes.

### C-20261213-31 · 2026-12-13 · 1.30.0: `debris` gate for backdrop left on a cut figure
- because: L-102 `backdrop-left-at-the-feet` (leg-gap backdrop, floor haze, shadow and specks, pinholes that the cut gates miss).
- New `debris FILES (--bg RRGGBB | --bg-from UNCUT) [--lying REGEX] [--fix]`: flags and removes backdrop pockets in the legs' rows, unoutlined haze and floor cast shadow in the feet band, loose floor pieces, and fills enclosed see-through specks and 1 px cracks.

### C-20261212-30 · 2026-12-12 · 1.29.0: `limbcut` gate for clothing cut with a swinging limb
- because: L-101 `clothing-swings-with-arm` (attack swings carried coat and shirt panels with the arm).
- New `limbcut STILL MASK --hand x0,y0,x1,y1 [--facing right|left] [--slab 1.8] [--side 0.14] [--cross 0.05]`: scores the piece a rig swings against the hand (widest row, pixels beside the hand, share across the torso middle) and fails a piece that holds more than the limb.

### C-20261212-29 · 2026-12-12 · 1.28.0: `rigid` gate for parts that must move as one piece
- because: L-100 `limb-cut-through-hand` (a walk rig's fixed arm line ran through the hand, so the hand pulsed).
- New `rigid STILL FRAMES --box x0,y0,x1,y1 [--match 0.85] [--torn 0.10] [--reach 8]`: each row of the boxed part must match exactly at one horizontal offset in every frame; it reports torn rows per frame. Use it on hands, forearms and props after any cutout rig.

### C-20261212-28 · 2026-12-12 · 1.27.0: shadows only on the floor; `islands` gate for animation frames
- because: L-099 (a priest's dark cassock, the background's hue, cut away by `bg --shadow` and excused by the `holes` gate; loose blood drops and rotation crumbs flickering in death and trip frames).
- `bg --shadow` and the `holes --source` gate count background-hued shade as cast shadow only in the bottom 12% of everything not background (figure plus shadow). Shade higher up is clothing and stays, or comes back with `holes --fill`.
- New `islands FRAMES|DIRS [--fix] [--speck 0.02] [--reach 3]`: drops pieces under 2% of the main body, slides pieces within 3 px back into contact and reports the rest. Run it on every built frame. A spawn-from-ground crop is the one place where separate pieces are expected.

### C-20261212-27 · 2026-12-12 · 1.26.0: `intact --ghost`; rig lessons (ghost limbs, split skirts)
- because: L-098 (two faults seen in play that `intact` passed: an arm's old outline left behind, a bride's gown split into legs).
- what: `intact --ghost F` (opt-in) flags frames whose dark outline pixels inside the figure grow past F of the still's: the old edge of a moved part. transparent-assets.md "Rigged frames" gains the refill-from-torso and one-piece-skirt rules.
- files: pxw.py (_inner_dark, cmd_intact, parser, VERSION), tests/test_pxw.py, skills/pixelwright/references/transparent-assets.md, LEARNINGS.md, plugin.json

### C-20261212-26 · 2026-12-12 · 1.25.0: `reflect` (1-bit water reflection)
- because: harvest rd-1bit-reflection (Reddit, 1yds0kl): a 2-colour scene's reflection made by flipping, laying a dither over the copy, shifting random single rows and erasing random pixels; no such builder existed. Ideas only, written fresh. Also RESEARCH R-P9a (LCD sub-pixel art, harvest rd-subpixel-art): out of scope for sprites.
- what: `reflect IN --out OUT [--gap 1] [--depth N] [--dither checker|bayer2|bayer4|none] [--density 0.5] [--fade] [--jitter 1] [--jitter-p 0.3] [--drop 0.05] [--seed N] [--only]`. Dropped pixels become transparent on an alpha sprite, else the border's most common colour, so no colour is added; JSON reports rows shifted, max shift, pixels dropped and new_colours. Same seed, same bytes.
- files: pxw.py (cmd_reflect, _reflect_bg, parser, VERSION), tests/test_pxw.py (test_reflect_mirrors_dithers_and_keeps_palette), skills/pixelwright/SKILL.md, README.md, RESEARCH.md, plugin.json

### C-20261212-25 · 2026-12-12 · 1.24.0: `bg --shadow` no longer eats dark clothes; `holes` sees it; `intact` for rigged frames
- because: user request: in game the pizza man and the riot cop had big see-through holes (trousers, armour), and a rigged attack swung a loose fist; `holes` had passed both stills with 0 bites, 0 leaked. `--shadow` grew into every pixel of the background hue at lower lightness (navy jeans and black armour on lavender), reaching inside through 1-2 px outline gaps (582 px on z07, 1600 on z10; 9 of 33 stills hit, z12 lost 733), and the gate excused the same pixels as shade.
- what: `--shadow` grows only through channels 3 px wide (3x3 opening), so it stops at outline gaps. `holes` counts shade inside the figure's closed outline as a leak, `--fill` restores leaked pixels inside the outline from the source, and reports `leak_left`. New `intact STILL FRAMES...`: frames made from one figure (cutout rig) must have no more pieces than the still (a loose limb) and no hue mass that grows (a doubled arm; `--lost` also flags shrinking). Hand count on generated stills is a vision step, not a script (colour blob counting was too noisy): see transparent-assets.md.
- files: pxw.py (remove_background, cmd_holes, _grow8, _open3, _inside_outline, _piece_masks, _pieces, _hue_mass, cmd_intact, parser, VERSION), tests/test_make.py (ShadowLeakAndIntact), skills/pixelwright/SKILL.md, references/transparent-assets.md, plugin.json

### C-20261212-24 · 2026-12-12 · 1.23.0: no more ghost faces: `holes`, safe `bg --holes`, `bg --shadow`
- because: user request: every Pixel Horde zombie had see-through holes in its face. `bg --holes 20` cleared any enclosed patch within tol 40 of the grey-lavender background, so it took grey-green skin and eye whites (5 bites, 355 px, on z01; all 30 stills hit). The tol-40 border flood also ate pale scalps that had no outline (z08: 655 px).
- what: `--holes` clears an enclosed patch only when its mean distance is within tol/4 (true gaps measured 4-7, bites 12-40). New `holes SPRITE [--source UNCUT] [--fill OUT] [--leak 12]` sorts enclosed patches into gap or bite, counts open bites as `leaked_px`, and restores bites. New `bg --shadow` grows the cut into the background's hue at lower lightness, so a safe `--tol 18` still drops the cast shadow. The guide references/transparent-assets.md ranks the routes: native alpha (gpt-image-2 `background: transparent`, LayerDiffuse), then a key colour the subject does not use, then a safe colour cut. After the fix, all 33 stills show 0 bites and 0 leaked pixels.
- files: pxw.py (remove_background, sprite_holes, cmd_holes, parser, VERSION), tests/test_make.py (GhostFaceTest), skills/pixelwright/SKILL.md, skills/pixelwright/references/transparent-assets.md, plugin.json

### C-20261211-23 · 2026-12-11 · 1.22.0: `blocks` (is it pixel art everywhere, at what size)
- because: user request: image models asked for W x H pixel art draw a much bigger picture made of blocks, sometimes at another density than asked and sometimes with painted or vector areas beside the blocks; wanted a test that finds the smallest block and checks it holds across the image, then a way to correct it. Auto `snap` read a clean 4x upscale as 2x and missed the soft 4x grid of 5/5 Boogu sheets.
- what: `run_scale` (block size from run lengths, lifted over chance, a tie goes to the whole number); `blocks_metrics` per 8x8-block tile: on_grid edge share, flat blocks (75 % within tol of the median), and a gradient test (colour change inside blocks as big as across lines, over a real range); `blocks_best` tries sizes 2-32 when the grid is weak and keeps the one with the fewest failing tiles. CLI `blocks IN [--expect WxH] [--scale N] [--tile N] [--heatmap OUT] [--fix OUT]`; exit 1 unless `pixel` and the expected size. Boogu sheets: 5/5 at 4 px, 192x192; clean 4x upscale: pixel, 0 failing tiles; Z-Image stills: no size holds (not-pixel, matches the offgrid finding).
- files: pxw.py (run_scale, blocks_metrics, blocks_best, cmd_blocks, parser, VERSION), tests/test_make.py (BlocksTest), skills/pixelwright/SKILL.md, README.md, plugin.json

### C-20261211-22 · 2026-12-11 · 1.21.0: `bg --fringe` peels the blend halo, `fringe_left` reports it
- because: user request: the Pixel Horde zombies showed stray light specks round every sprite. The sheets had been keyed by an ad-hoc RGB-sum cut (344 lavender edge pixels on one sheet); pixelwright's own snap, bg, palette, clean chain left 3, but nothing reported a halo, and plain distance peeling ate real yellow outline pixels.
- what: `remove_background(..., fringe=F)` / `bg --fringe F` / recipe `background.fringe` peel, up to two rings, edge pixels whose colour lies on the line between the background and an 8-neighbour inside the sprite (t 0.1-0.9, off the line by at most F x tol/4). Every bg result reports `fringe_left` (edge pixels within 2 x tol) with a hint naming --fringe.
- files: pxw.py (remove_background, cmd_bg, recipe, VERSION), tests/test_make.py (BgFringeTest), skills/pixelwright-make/references/recipe.md, plugin.json

### C-20261211-21 · 2026-12-11 · 1.20.0: `offgrid` check (half pixel art, half vector)
- because: user request: Z-Image "pixel art" zombie renders came out partly vector-style (smooth helmet curves, anti-aliased round eyes) beside true pixel areas; nothing flagged it (`tells` reads every pixel of a 1024 render as a speck).
- what: new command `offgrid IN [--heatmap OUT] [--fix OUT]`: share of strong edges whose gradient runs 15-75 degrees off the axes; flags above 0.30 (calibrated on 25 renders: smooth ones 0.32-0.45, clean pixel ones 0.09-0.28), lists 64 px smooth regions, tints them on a heatmap and, with --fix, rebuilds the picture on a real grid through `pixelize`. Exit 1 when flagged.
- files: pxw.py (offgrid_metrics, cmd_offgrid, VERSION), tests/test_make.py, README.md, SKILL.md, plugin.json

### C-20261211-20 · 2026-12-11 · docs: gallery
- because: user request: a picture of the new `twinkle` effect, a more extensive wiki gallery and more in the README.
- what: make_effects.py draws ten more fixtures and runs them as frames briefs or commands (twinkle, lamp glow, sparks, puffs, lava cycle, banner bend, arc, fill, glint, rain): Effects Catalog sections 21 to 30. New wiki Gallery page with every picture grouped by job. README gains three rows of effect GIFs and links to both pages. No packaged file changed; the first twenty GIFs rebuilt byte-identical.
- files: .github/make_effects.py, README.md

### C-20261211-19 · 2026-12-11 · 1.19.0: `twinkle` effect (rain-drop sparkle)
- because: user request: study the rain-drop sparkle around a rune greatsword item card (pale blue 1 px dots, plus and x crosses, short diagonal streaks scattered round the blade) and add it. Nothing made a looping shimmer over an item; `sparks` throws and cools from a source.
- what: new effect `twinkle` (box, colours [bright, dim], count, life, loop, fall, slant, xShare, seed): each mote falls a short slant as a dot with a 1 px streak, turns into a plus or x with dim arms, then a dot; phases seeded so the strip loops. Doc row and a sparkle rule in effects.md. Existing effects unchanged.
- files: pxw.py (fx_twinkle, EFFECTS, VERSION), tests/test_pxw.py, references/effects.md, plugin.json

### C-20261211-18 · 2026-12-11 · 1.18.0: `palette --reduce merge` (palette-snapper harvest)
- because: harvest notes on palette-snapper (Hugo-Dz/spritefusion-palette-snapper, https://github.com/Hugo-Dz/spritefusion-palette-snapper, MIT; credit to its author, written fresh from our notes, no code copied). Median cut averages boxes, so `--colours N` invented colours the render never had and lost small true ones. Measured on synthetic blur+noise sprites (6 true colours, N=6), median vs merge: tuning A err 0.0551 vs 0.0553, invented 6/6 vs 0/6, truth 4/6 vs 5/6; tuning B err 0.0538 vs 0.0392, invented 5/6 vs 0/6, truth 3/6 vs 6/6; held-out err 0.0511 vs 0.0361, invented 4/5 vs 0/6, truth 3/6 vs 6/6. Threshold 0.03 kept (0.02 and 0.05 no better on the tuning pair).
- what: new `merge_reduce(px, n, thr=0.03)`: colours walked most to least frequent, each joins the nearest OKLab cluster within thr or starts one with its own colour, then the closest clusters merge (the commoner colour stays) until n remain; no averaging. `pxw.py palette --colours N --reduce merge [--merge-threshold T]` and recipe `{"colours": N, "reduce": "merge"}`. Default stays `median`: existing outputs byte-identical (checked against 1.17.0 on two inputs). pixelwright-make SKILL.md recommends merge.
- files: pxw.py (merge_reduce, reduce_colours, cmd_palette, make palette step, parser, header, VERSION), tests/test_make.py, pixelwright-make/SKILL.md, references/recipe.md, plugin.json

### C-20261205-17 · 2026-12-05 · 1.17.0: `rain` overlay (SadfaceRL harvest)
- because: SadfaceRL's rain card (CC BY-NC-ND 3.0, method only, written fresh): one short streak held 3 frames at each of 4 spots, copies started on different frames, 2 or 3 shades just above the background, a rogue one-frame drop. Nothing in pixelwright made weather.
- what: new `pxw.py rain OUTDIR [--bg scene.png] [--size WxH] [--drops N] [--shades N] [--len N] [--positions N] [--hold N] [--step N] [--slant N] [--rogue N] [--base HEX] [--lift L]` writes a transparent strip that tiles plus a sheet JSON (100 ms); with `--bg` also loop.gif and a contrast check (exit 1 when drops average more than `--max-lift` OKLab lightness over the scene or over 25% of drop pixels are darker than the scene under them). `--adapt` (with `--bg`) lifts the scene pixel under each drop instead, added after the held-out sunset gradient failed with any flat palette. Independent check fixes: bad `--base` exits 2, not a traceback; drops covering over half the canvas fail (`coverage`); the contrast warning says invisible or darker (a lift of exactly 0 counts). Rule added to pixelwright-animate/references/effects.md (Weather). Output of existing commands is unchanged.
- files: pxw.py (_rain_shades, rain_frames, cmd_rain, parser, header, VERSION), tests/test_pxw.py (TestRain), pixelwright/SKILL.md, references/effects.md, plugin.json
### C-20261205-16 · 2026-12-05 · 1.16.0: `clusters` noise report (pixel-grimoire parts 1-3 harvest)
- because: Pixel Grimoire parts 1-3 (read in a browser; harvest notes, all rights reserved, written fresh). Most of it was already covered: orphan cleanup (`clean --orphans`), staircase steps (`lines`), squash, hue-shifted ramps, integer export. Not covered: part 2's rule to keep as few clusters as you can and avoid weak (corner-only) links. `clean --orphans` fixes pixels without counting them, so nothing measured how noisy a sprite was.
- what: new `pxw.py clusters sprite.png [--small 2] [--max-orphans 0]` reports clusters (8-connected, same colour) per colour and per 100 opaque px, orphans with their positions, small clusters and weak links; exit 1 when orphans exceed --max-orphans (raise it to keep orphans that are meant, like eyes or stars). Independent check: no count bugs in 7 held-out cases; colour keys now carry alpha when below 255, since alpha splits clusters. Output of existing commands is unchanged.
- files: pxw.py (cmd_clusters, parser, header, VERSION), tests/test_pxw.py (ClustersTest), pixelwright/SKILL.md, plugin.json

### C-20261205-15 · 2026-12-05 · 1.15.0: `aa`, `tells --colour`, `clean --square-lines` (pixel-grimoire harvest)
- because: pixel-grimoire posts on anti-alias, colour and lines (harvest notes, all rights reserved, written fresh): a halftone darker or lighter than both colours it joins, anti-alias on 1:1 steps and concentric bands passed every gate (tells and lines gave the same answer on the good and bad copies); no whole-image colour check; `--corners` had no 4-connected mirror. Held-out inputs: a 2:1 slope (8 of 8 wrong halftones flagged, 0 false), a muted sprite (complementary, no warning), an outlined ellipse (12 diagonal joins to 0, no fill pixel changed).
- what: new `pxw.py aa sprite.png [--min-step 2]` (exit 1 on wrong_value, aa_on_diagonal or bands over 0.5); `tells --colour [--loud 0.25] [--max-hues 3]` adds hue_families, loud_share, scheme and colour_warn (warnings only, ok unchanged); `clean --square-lines [COLOR]` and recipe `"square_lines": true` fill diagonal-only joins (not with corners). Rules added to pixelwright-make/references/recipe.md (anti-alias, colour, shading, export) (the coloured-inner-line rule went to recipe.md, not the make SKILL.md Outline bullet the notes named, to keep SKILL.md under 200 lines). Output of existing commands is unchanged. Independent check fix: a 1-px line's own strips counted as halftones (good 2:1 thin-line slope scored halftones 22, wrong_value 14); a halftone must now be rarer than both colours it joins, or strictly between them and rarer than the commoner one (now good 8/0, bad wrong_value 8).
- files: pxw.py (aa_metrics, cmd_aa, colour_metrics, cmd_tells, square_lines, cmd_clean, make clean step, parser, header, VERSION), tests/test_make.py (TestGrimoire), pixelwright/SKILL.md, pixelwright-make/SKILL.md, references/recipe.md, plugin.json

### C-20261205-14 · 2026-12-05 · 1.14.1: fixes from independent checks of ramp --material, lines and ysort
- because: independent checks: metal temperature rule rejected white-highlight steel, grey chrome and hue-shifted gold; lines passed one bad step as a pattern or V-curve (4 false passes in 20); ysort chained a slope into one piece and split signpost arms off their post.
- what: ramp --material metal: temperature and chroma now warn (hued steps only), fails stay step count and value range. lines: one odd step in an even line is broken, a pattern must repeat twice in full. ysort --split: new --span (default 4) caps a piece's contact drift; new --overhang joins hanging pieces to their lowest touching neighbour; note explains negative offsets. Output of the other commands is unchanged.
- files: pxw.py (ramp_material, _rhythm, cmd_ysort, parser, VERSION), tests/test_make.py (TestRampMaterial, TestLines, TestYSort), SKILL.md, plugin.json

### C-20261205-13 · 2026-12-05 · 1.14.0: `ysort` offsets (saint11 harvest)
- because: saint11 TopDownTricks card: draw order is y plus an offset at the ground contact, floating objects use where they would touch the ground, tall or L-shaped objects split into pieces with their own offsets; shadow wrote only a feet anchor.
- what: `pxw.py ysort prop.png [--split] [--tol 2] [--float H] [--slices dir] [--json f]` reports each piece's columns and sort row (ground contact) and can write each piece as a PNG.
- files: pxw.py (cmd_ysort, parser, header, VERSION), tests/test_make.py (TestYSort), SKILL.md, plugin.json

### C-20261205-12 · 2026-12-05 · 1.13.0: `lines` step rhythm (saint11 harvest)
- because: saint11 Fundamentals2 card: regular lines keep one step length, irregular ones repeat a pattern (2,2,3), curves shorten to the corner then lengthen, L-corners make thick spots; only iso diagonals were checked (isolines).
- what: `pxw.py lines sprite.png [--color HEX] [--min-len 6]` cuts edges (or one line colour) into step segments and labels each regular, pattern, curve or broken; broken segments and, with --color, 2x2 thick spots fail.
- files: pxw.py (cmd_lines, _rhythm, parser, header, VERSION), tests/test_make.py (TestLines), SKILL.md, plugin.json

### C-20261205-11 · 2026-12-05 · 1.12.0: `ramp --material` (saint11 harvest)
- because: saint11 Metal, Ice and Goo cards: metal lights cooler and greyer than its darks with a strong backlight, a six-step ice ramp topped by snow white, four slime tones with a hard specular; ramp --check knew no materials.
- what: `ramp --check pal --material metal|ice|slime` gates the material rules instead of the chalky/burn flags (those stay in the JSON as info) and lists each failed rule; plain --check is unchanged.
- files: pxw.py (ramp_material, cmd_ramp, parser, header, VERSION), tests/test_make.py (TestRampMaterial), SKILL.md, plugin.json

### C-20261205-10 · 2026-12-05 · 1.11.0: `gait --quad` footfall order (saint11 harvest)
- because: saint11 4LegsWalk card: a quadruped walks as two offset bipeds, legs landing in a fixed order; independent check of loopplan asked for its single-length and shuffled-offset behaviour to be stated; effects.md still told readers to ignore fxcheck blanks by hand.
- what: `pxw.py gait --quad LH.png LF.png RH.png RF.png` reads four leg-layer strips, finds each leg's landing frame at the ground row and passes when they land left hind, left fore, right hind, right fore (any start, cyclic); it reports gaps and flags paired landings (trot). loopplan help states both behaviours; effects.md points at fxcheck --allow-blank.
- files: pxw.py (cmd_gait, _gait_quad, loopplan help, header, VERSION), tests/test_pxw.py (TestGaitQuad), effects.md, SKILL.md, plugin.json

### C-20261205-9 · 2026-12-05 · 1.10.0: fxcheck `--allow-blank` (saint11 harvest)
- because: saint11 Electric and Explosion cards: electricity puts blank frames between bolts on purpose; effects.md told the reader to ignore fxcheck's empty-frame count by hand.
- what: fxcheck reports `inner_blank` (blank frames between drawn ones) and warns on them; `--allow-blank` marks them intended and fails only two blanks in a row (they read as the effect ending). Gate results of existing calls are unchanged; the JSON gains inner_blank and, when blanks are found, a warn line.
- files: pxw.py (cmd_fxcheck, parser, header, VERSION), tests/test_pxw.py (TestFxBlank), effects.md, plugin.json

### C-20261205-8 · 2026-12-05 · 1.9.0: `loopplan`; glitch edge fixes (saint11 harvest)
- because: saint11 loop, indoors and Water cards: overlap part loops of different lengths so the repeat hides, and start copies at different phases; independent check of glitch 1.7.0 found crashes on 1 px sprites and --amount 0 and a 2x2 sprite that never passed.
- what: `pxw.py loopplan 8 12 16 [--spread 2] [--instances K] [--ms 100]` prints the combined period (LCM), the lengths within --spread of each with the longest period, and spread start offsets. glitch: --amount under 1 is a usage error, the corrupt block fits 1 px sprites, the V-sync jump fits short sprites, and a frame that comes out unchanged is redrawn with another kind.
- files: pxw.py (cmd_loopplan, _lcm_all, cmd_glitch, _glitch_frame, header, VERSION), tests/test_pxw.py (TestLoopPlan, TestGlitchEdges), SKILL.md, plugin.json

### C-20261205-7 · 2026-12-05 · 1.8.0: `cycle-mirror` (saint11 harvest)
- because: saint11 TopDownRun and Walk cards: the second half of a run is a mirror of the first except hair and other asymmetric parts; pixelwright had no such generator.
- what: `pxw.py cycle-mirror half.json out [--keep mask.png]` appends each frame mirrored left to right; pixels under --keep are restored unmirrored and their mirror image cleared; gate: kept pixels exact, warns when every frame is its own mirror.
- files: pxw.py (cmd_cycle_mirror, header, VERSION), tests/test_pxw.py (TestCycleMirror), SKILL.md, plugin.json

### C-20261205-6 · 2026-12-05 · 1.7.0: `glitch` loop (saint11 harvest)
- because: saint11 Glitch and Holograms cards: strip displacement, bad V-sync with bars, scanlines, one noise and one blank frame per loop; pixelwright had no glitch effect.
- what: `pxw.py glitch sprite.png out [--frames 10] [--amount 3] [--seed 0] [--no-noise] [--no-blank]` writes a seeded looping strip in the sprite's own colours; gates: no new colours, every non-noise middle frame differs from the still.
- files: pxw.py (cmd_glitch, _glitch_frame, header, VERSION), tests/test_pxw.py (TestGlitch), SKILL.md, plugin.json

### C-20261205-5 · 2026-12-05 · 1.6.0: `shine` band sweep (saint11 harvest)
- because: saint11 Shine card: a white slanted band sweeps across the sprite; pixelwright mentioned shine but had no generator.
- what: `pxw.py shine sprite.png out [--frames 4] [--width 2] [--slant 1] [--flash]` writes a looping strip and sheet JSON; gates: only the band colour is new, nothing outside the opaque pixels changes. New `_save_strip` helper. Provenance headers for saint11-squash and saint11-shine.
- files: pxw.py (cmd_shine, _save_strip, header, VERSION), tests/test_pxw.py (TestShine), SKILL.md, plugin.json

### C-20261205-4 · 2026-12-05 · 1.5.0: `squash` mass gate (saint11 harvest)
- because: saint11 Squash card (https://saint11.art/blog/pixel-art-tutorials/): when width changes, height changes too; effects.md stated the 15 % rule with no check.
- what: `pxw.py squash sheet.json [--rest 0] [--tol 0.15]` reports each frame's opaque area, box and ratios against the rest frame and fails a frame whose area drifts past --tol or that changes one axis past --tol while the other stays within 2 %.
- files: pxw.py (cmd_squash, VERSION), tests/test_pxw.py (TestSquash), skills/pixelwright/SKILL.md, effects.md, plugin.json

### C-20261205-3 · 2026-12-05 · 1.4.0: `tutorial` cards and saint11 craft rules
- because: user request: make animated tutorial GIFs, like pixel artists' tutorial cards, for the wiki and README;
  a harvest of saint11's 79 tutorial cards (https://saint11.art/blog/pixel-art-tutorials/).
- what: `pxw.py tutorial card.json out` renders a card (title band, labelled panels looping their own art, `*word*`
  highlights, do/don't tags, footer) to a GIF, a still and a JSON report; gates fail a title, label, note or art
  that does not fit and keep one exact palette across frames; the loop is the panels' common multiple. New
  references/tutorial-cards.md; effects.md and recipe.md gain the cards' craft rules (contrast and blank frames,
  squash keeps mass, sub-pixel motion, loop lengths, metal and line rules).

### C-20261205-2 · 2026-12-05 · 1.3.1: fixes from an independent check of 1.3.0
- because: a verifier found six faults in the SLYNYRD commands.
- what: `isocircle --w` under 2 and `screen` with a zero or negative size (or tile) are usage errors (exit 2), not
  tracebacks; `parallax --width` under 1 is a usage error; `screen` adds `no_exact_scale` (warning and error, exit
  1) when the native size scales exactly onto none of the displays; `isolines` fails the line next to a 1 px
  wobble that the walk cut out as a tiny off-rhythm piece (`jags`), and no longer counts a flat run with a corner
  pixel as a 5th diagonal on odd-height diamonds (32x16 and 32x17 diamonds give 4 segments, 0 fails).
- files: pxw.py (`isoline_report`, `_run_segments`, `cmd_isocircle`, `cmd_screen`, `cmd_parallax`, `VERSION`),
  tests/test_make.py (TestSlynyrdFixes, 5 tests), tests/test_pxw.py (SlynyrdFixTest), plugin.json.

### C-20261205-1 · 2026-12-05 · 1.3.0: SLYNYRD harvest (ramp shape, wheel palettes, iso lines, NES budgets, flash, parallax, strike, screen)
- because: technique harvest of the SLYNYRD Pixelblog (slynyrd.com; all rights reserved, so every rule is
  paraphrased and every line written fresh from the harvest notes). Gaps it found: no ramp-shape check beyond
  chalky lights, no hue-wheel palette, no 2:1 line-rhythm gate, no NES colour rules per sprite and scene, no hit
  flash, no parallax loop maker, no attack timing gate, no native-resolution or tile-fit check.
- what: `ramp --check` adds HSB per step, `lightness_monotonic`, `ramp_burn` (fail), `ramp_sat_peak_edge`,
  `ramp_heavy_dark`, `hue_shift_deg`, `ramp_flat_hue`, `ramp_cool_lights` (warnings); a non-monotonic or burnt
  ramp now exits 1 (output gains keys; chalky behaviour unchanged). `ramp --wheel N [--desat D] [--png]`.
  New `isolines`, `isocircle`, `flash`, `parallax`, `strike`, `screen`. `fit --target nes --sprite|--scene
  [--shared]` (NES table membership within dE76 6; plain `fit` is byte-identical).
- decisions: the NES table is the usual emulated 2C02 one with blacks folded (55 entries; the note says 54);
  with `--sprite` the background-cell budgets are reported but do not fail; `screen` without `--native` lists
  natives exact on at least one display (the plan's own test needs 480x270, not exact on 1440p); strike tests
  live in tests/test_pxw.py (repo layout), not a new test_strike.py; `follow_moves_far` measures how far the F
  box reaches outside the last smear's box.
- held-out fixes: `isolines --tile` accepts both diamond lattices (4 px or 2 px tips; `pxw.py iso` makes the
  2 px kind, which first read as 32 misaligned px); the parallax seam rule uses the mean column step when flat
  areas make the median 0.
- files: pxw.py (`ramp_shape`, `wheel_palette`, `cmd_isolines`, `cmd_isocircle`, `nes_budget`, `cmd_flash`,
  `cmd_parallax`, `cmd_strike`, `cmd_screen`, `VERSION`), tests/test_make.py (TestSlynyrdMake, 12 tests),
  tests/test_pxw.py (SlynyrdAnimTest, 6 tests), pixelwright SKILL.md, pixelwright-make references/recipe.md,
  pixelwright-animate references/timing-and-gates.md, README.md, plugin.json.

### C-20261204-1 · 2026-12-04 · 1.2.0: `legible`
- because: technique harvest of LucasJRamos/spritekiln (MIT; idea credited, written fresh from the harvest notes, no
  code copied). Nothing checked whether a sprite stays readable on its floor under the scene's tint, or whether a
  small part (a weapon, a face) vanishes in one frame. `legible` reports tinted L* median/p90, contrast to the floor,
  area, colours and brief region pixels per frame; misses are warnings, exit 0.
- files: pxw.py (`cmd_legible`, `_lstar`, `_legible_mask`, `VERSION`), tests/test_pxw.py (LegibleTest, 3 tests),
  pixelwright SKILL.md, plugin.json.

### C-20261203-5 · 2026-12-03 · 1.1.0: `cubenet` and `ladder`
- because: harvest of Retro Diffusion's "Retro Craft" launch email (product ideas only, no code seen; note in
  ai-docs/notes/2026-12-03-retro-craft-email-harvest.md). Blocks folded from one cross sheet and one item redrawn at
  16/24/32 px were missing; seam checks for tiling textures already existed (`tile` reports `seam_ratio`).
- files: pxw.py (`cmd_cubenet`, `cmd_ladder`, `VERSION`), tests/test_pxw.py (BlockTest, 5 tests),
  pixelwright-make SKILL.md, README.md, plugin.json.

### C-20261203-4 · 2026-12-03 · 1.0.0: first stable release; README gallery; wiki brought up from 0.8.4
- because: user request ("do a 1.0 release on pixelwright and update its readme and wiki"). The version marks the
  CLI, recipe and brief formats as stable, so a breaking change now needs 2.0. One fix, found by running the new
  wiki recipes: `loopcheck` on idle-breathe's output folder crashed (the strip saved beside the frames has another
  size); a folder now keeps frames of the common size, in natural order (f_10 after f_9).
- files: plugin.json, pxw.py (`VERSION`, `cmd_loopcheck`), tests/test_pxw.py (LoopCheckTest), README.md (gallery, commands by job, recipes link),
  .github/make_gallery.py (draws every picture in code, runs pxw.py on it and writes them into the wiki's images/recipes); wiki: new Recipes
  page, Home, Commands, Versions and upgrading, sidebar and footer at 1.0.0

### C-20261203-3 · 2026-12-03 · 0.41.0: sprite-gen harvest: measured key, run-length pitch, loop gate, idle breath
- because: technique harvest of aldegad/sprite-gen (Apache-2.0; credited, written fresh from the notes; R-20261203-1).
  `bg --key measured|auto`: border-ring background, edge-connected flood, line unmix; synthetic disk scenes:
  pink on magenta lost 4900 -> 0 interior px, dark shaded green left 34864 -> 0 background px, red on green edge
  colour error 82.1 -> 0.0. `snap --pitch-fallback runlen` (default): modal same-colour run when no grid is found
  (real AI panel 410x714 unchanged -> 70x119). `loopcheck` and `fxcheck --loop`: loop_seam_ok now needs seam over
  the median step <= 2.0 and no jump frame (flow-off >= 3.0); the old max rule stays as loop_seam_ok_max (a clip
  with one big inner jump passed it). `anim --find-loop` window search adds a velocity term (beta 5, radius 3), so
  its picked window can change. `idle-breathe`: chest rows widen, head/legs 0 px changed. Recolor: note only.
- files: pxw.py (`measured_key`, `key_check`, `runlen_pitch`, `snap_with_fallback`, `loop_metrics`, `_loop_search`,
  `cmd_loopcheck`, `idle_breathe_frames`), tests/test_make.py, tests/test_pxw.py, pixelwright-make and
  pixelwright-animate SKILL.md, RESEARCH.md, plugin.json, VERSION

### C-20261203-2 · 2026-12-03 · 0.40.0: pxw.py nineslice (9-slice margins gate and stretched preview)
- because: technique harvest gh-pixelbolt of skulitom/Pixelbolt (MIT; its craft notes on 9-slice UI pieces), written
  fresh: pixelwright had no check that a panel 9-slices; held-out rounded button with a mid-edge rivet: before 0
  broken columns flagged, after 2; clean button grown to 96x20 differs from one drawn at that size by 0 px
- files: pxw.py (`cmd_nineslice`, `_ns_span`, `_ns_bad`, `_ns_stretch`), tests/test_pxw.py, pixelwright-make SKILL.md,
  plugin.json, VERSION

### C-20261203-1 · 2026-12-03 · 0.39.0: pxw.py carve (four views to slices), stack --squash and --outline
- because: technique harvest gh-sprite-stacking of danielwh2/sprite-stacking (MIT), written fresh: voxel IoU
  against ground truth, carve vs extruding TOP (the only route before): car 1.000 vs 0.547; held-out tower
  (--round) 0.949 vs 0.337, house 0.979 vs 0.682. The tower showed --round clipping a square base (0.860), so
  slices as wide as the footprint both ways now keep the TOP outline
- files: pxw.py (`carve_views`, `_split_views`, `_view_mask`, `_crop_view`, `_fit`, `_thin_runs`, `cmd_carve`;
  `stack_sprite(squash=, outline=)`), tests/test_make.py (two carve tests), pixelwright-make SKILL.md, plugin.json

### C-20261202-11 · 2026-12-02 · 0.38.0: pxw.py pad --beside (new cast member at the master's pixel size)
- because: technique harvest lo-askcast of 0x0funky/agent-sprite-forge (MIT, pixel_look.py ask-cast), written
  fresh: FLUX.3 Klein edit, master at block 8, 3 seeds: new character drawn alone 5/6/4, beside the master 7/7/8;
  through the tool (master at 10) the new mage read 9
- files: pxw.py (`_pad_beside`, pad `--beside`), tests/test_pxw.py, pixelwright-make SKILL.md, plugin.json, VERSION

### C-20261202-10 · 2026-12-02 · 0.37.1: pixelfx ready-made effects as the first FX route
- because: technique harvest lo-pixelfx (patch-gg/pixelfx, MIT): two exported sheets through `pxw.py fxcheck`;
  campfire loop passed, hit-flash one-shot failed (5 empty tail, 4 duplicate freeze frames, 5 px edge clip)
- files: pixelwright-animate SKILL.md (fallback FX line), plugin.json, pxw.py VERSION

### C-20261202-9 · 2026-12-02 · 0.37.0: pxw.py pixelize (flat lineless master to pixel art by majority vote)
- because: technique harvest lo-hibit of 0x0funky/agent-sprite-forge (MIT, hibit finish), written fresh: box or
  Lanczos downscale then palette blends edges into in-between colours; held-out flat knight 80 px, 16 colours:
  lone pixels 8.8% -> 0.9%, in-between colours 16% -> 0
- files: pxw.py (`_kmeans_pp`, `_nearest_idx`, `_auto_outline`, `pixelize`, `cmd_pixelize`), tests/test_pxw.py,
  pixelwright-make SKILL.md (hi-res art line), plugin.json, pxw.py VERSION

### C-20261202-8 · 2026-12-02 · 0.36.0: pxw.py locality and unpad --before/--edit (edit locality gate)
- because: technique harvest asf-edit-locality of 0x0funky/agent-sprite-forge (MIT, edit_locality_check), written
  fresh from the harvest notes: unpad accepted any model edit, including a shifted sprite or a smudged border
- files: pxw.py (`_parse_boxes`, `_box_mask`, `locality_check`, `_locality_diff_png`, `cmd_locality`, unpad
  `--before/--edit/--threshold/--max-changed/--max-mae`), tests/test_pxw.py (LocalityTest, `locality_cases`),
  pixelwright-make SKILL.md (pad/unpad line), plugin.json, pxw.py VERSION
- six synthetic edits of a padded 32x32 sprite (arm recolour, + face darkened 40, 2 px shift, noise sigma 6, border
  smudge, 20-level drift): unpad alone right on 2/6, with the gate 6/6 (the drift fails on MAE 17.48 alone). Held
  out (40x28 sprite, seed 11): 2/6 -> 6/6. unpad without `--before` is unchanged.
### C-20261202-7 · 2026-12-02 · 0.36.0: pxw.py gait and anim --ground-speed (walk speed from the contact foot)
- because: technique harvest asf-ground-speed of 0x0funky/agent-sprite-forge (MIT, pixel_motion measure), written
  fresh from the harvest notes: no command told a game how fast to move a walk cycle, so feet slid
- files: pxw.py (`_band_edges`, `gait_measure`, `cmd_gait`, anim `--ground-speed`, `--fps`), tests/test_pxw.py
  (GaitTest, `walk_in_place` fixture), pixelwright-animate references/model-effects.md, plugin.json, pxw.py VERSION
- synthetic walk 0.5-3 px/frame, 0 and 2 % specks: before (body-centroid drift) 0.00-0.01, after within 0.143
  px/frame of the truth, stride 12 of 12. Least-squares slope per stance run instead of the source's two-drawing
  median. Held out (2.5 px/frame, 16-frame cycle, facing left, staff, specks): 3.40 first (specks broke the staff
  test), 2.464 after the 3-of-4-rows pole rule; a second fresh held-out (1.25, cycle 10, staff, 3 %) read 1.30.
### C-20261202-6 · 2026-12-02 · 0.36.0: loop period (lag profile) for anim --find-loop and pxw.py loop
- because: technique harvest asf-gait-period of 0x0funky/agent-sprite-forge (MIT, video2dsprite gait loop), written
  fresh from the harvest notes: one noisy wrap pair decided the loop window, so non-cycle lengths could win
- files: pxw.py (`_parabola`, `_loop_period`, `cmd_loop`, anim `--period-min/--period-max`), tests/test_pxw.py
  (LoopPeriodTest, `walker` fixture), pixelwright-animate references/model-effects.md, plugin.json, pxw.py VERSION
- whole-cycle windows on the walker (T 8, 10.5, 12.3, 14; seeds 0-3): noise 8 13/16 -> 16/16, noise 20 13/16 ->
  16/16, noise 0 16/16 both. Held out (T 17.6, noise 20, seeds 0-3): 1/4 -> 4/4. Behaviour change: `anim --slots
  --find-loop` now picks whole cycles first and falls back to the old search only when no period is found.
### C-20261202-5 · 2026-12-02 · 0.36.0: anim --hold (temporal palette hysteresis)
- because: technique harvest asf-temporal-hysteresis of 0x0funky/agent-sprite-forge (MIT, video2dsprite finisher),
  written fresh from the harvest notes, no code copied: noisy video frames flip still pixels between shades
- files: pxw.py (`_hold_quantise`, `_index_changes`, anim `--hold`, `--alpha-band`, `--hold-once`), tests/test_pxw.py
  (HoldTest), pixelwright-animate references/model-effects.md (Flicker section), plugin.json, pxw.py VERSION
- still-pixel flips per frame pair on the 8-frame test loop: 58.5 -> 21.2 (sigma 3), 71.7 -> 33.8 (6), 88.8 -> 50.2
  (10), error and motion recall unchanged. Held out (48 px, 12 frames, sigma 8, seeds 10-13): 80.4 -> 42.8.
  Off by default; plain anim output is byte-identical.
### C-20261202-4 · 2026-12-02 · 0.35.0: fxcheck wisps and hold endings, tail and centre reports
- because: technique harvest of baenv/beanfx (MIT), its craft gates for one-shots (fade to wisps at most 5 % of the
  peak, no wasted blank cell, a held ending, a centred cell), written fresh from the harvest notes, no code copied
- files: pxw.py (`cmd_fxcheck`, fxcheck parser), tests/test_pxw.py (test_fxcheck_beanfx_tail_hold_centre),
  pixelwright-animate references/timing-and-gates.md (fxcheck section), plugin.json, pxw.py VERSION
- every run reports `trailing_empty`, `tail_ratio`, `centre_offset_px`; `--wisps [share]` and `--hold` replace the
  empty-end gate for effects that fade to wisps or end held. Held out: beanfx's meteor (180 frames) and sigil (90)
  demo sheets fail the plain gate and pass `--wisps` at tail ratios 0.015 and 0.0008. The default gate is unchanged.
### C-20261202-3 · 2026-12-02 · 0.34.1: tells (speckle, even detail, exact mirror)
- because: technique harvest aseprite-ai-artist (with-pebbly/aseprite-ai-artist, MIT, rules/92 generated-art tells;
  written fresh from the harvest notes, no code copied): the tells aw.py pixel does not measure
- files: pxw.py (`tells_metrics`, `cmd_tells`, TELLS_* thresholds), tests/test_pxw.py (TellsTest, 3 tests),
  pixelwright-make SKILL.md (Step 3 line), plugin.json, pxw.py VERSION
- `tells <sprite.png> [--tile 8] [--json]` prints speckle_share, detail_cv, mirror_lr, tells and first specks.
  Thresholds tuned on 4 hand-placed vs 19 AI sprites (snapped, 16 colours): mean tells AI 1.05, hand 0.00, AUC
  0.947 (speckle_share alone 0.868; detail_cv 0.382 and mirror_lr 0.434 do not separate). Held-out pair reversed
  (hand sprite 1 tell, AI sprite 0), so the command reports and never gates. Existing commands unchanged.

### C-20261202-2 · 2026-12-02 · 0.34.0: aseprite export, iso tiles, doctor without numpy
- because: technique harvest of Orama-Interactive/Pixelorama (MIT): its Aseprite exporter and flat-to-isometric
  effect, written fresh from Aseprite's public file spec and the harvest notes (no code copied); doctor crash found
  during the harvest
- files: pxw.py (`write_aseprite`, `read_aseprite`, `cmd_aseprite`, `flat_to_iso`, `cmd_iso`, BAYER4 guard),
  tests/test_pxw.py (AsepriteAndIso, 4 tests), pixelwright-make SKILL.md (two lines), plugin.json, pxw.py VERSION
- `aseprite OUT frames... [--sheet W] [--duration ms,..] [--tag name:A-B[:dir]]` writes one RGBA layer, a palette
  chunk and tags; with no frames it summarises OUT. A third-party reader (PyPI `aseprite` 0.1.1) read a 4-frame
  file back with matching durations, tags and pixels on all 4 frames. `iso IN OUT [--scale N]` maps a square
  texture to a 2:1 diamond with 0 new colours (Pillow rotate+squash: 114 and 319 new colours on the same two
  inputs); scale 1 shows half the texels in a checkerboard, scale 2 all of them. `doctor` no longer crashes when
  numpy is missing (BAYER4 was built at import). Existing commands unchanged.

### C-20261202-1 · 2026-12-02 · 0.33.0: anim --light-layer and fxcheck (effect sheets)
- because: technique harvest patchgg-pixelfx (patch-gg/pixelfx, MIT, two-buffer method after Hugo Duprez; written
  fresh from the harvest notes)
- files: pxw.py (`_bayer_alpha`, `_light_frame`, `_sheet_frames`, `cmd_fxcheck`, anim flags, usage text),
  tests/test_pxw.py (TestFxLight, 2 tests), pixelwright-animate SKILL.md (standalone effects line),
  references/model-effects.md (Glow and smoke), references/timing-and-gates.md (Free-standing effect sheets),
  plugin.json, pxw.py VERSION
- `anim` without the flag is unchanged. `--light-layer` writes a palette sheet with Bayer 4x4 dithered soft alpha
  and an additive `<name>_light.png` with 4 alpha steps: a simulated torch kept 20 colours and its full 0.8398 glow
  coverage (plain anim: 21 colours, coverage 0.0703); held-out explosion 20 colours (plain: 26), coverage 0.1406 of
  0.1406. `fxcheck` gates one-shots that do not end empty and opaque pixels on a frame border, counts empty and
  duplicate frames, and checks a loop's seam.

### C-YYYYMMDD-n · date · one-line summary`, then `because:` (IDs or "user request"), `files:` (file and section), and a sentence on what changed. Cite section headings, not line numbers.

### C-20261201-1 · 2026-12-01 · 0.32.0: atlas (mixed-size sprites into engine atlas pages)
- because: technique harvest d12-praxinoscope (DozenTwelve/Praxinoscope, MIT, its `export` command; written fresh)
- files: pxw.py (`shelf_pack`, `cmd_atlas`, usage text), tests/test_pxw.py (1 test), pixelwright-make SKILL.md
  (engine bullets), plugin.json, pxw.py VERSION
- `pack` refuses mixed sizes. `atlas` shelf-packs any sizes tallest first into `--max` pages, repeats each
  sprite's edge pixels `--extrude` times and writes TexturePacker hash JSON. On 26 sprites (24 of 32x48, one 96,
  one 32): padded strip fill 0.197, atlas fill 0.471, edge leaks 966 without extrude, 0 with it; held-out set the
  same fill and 2 leaks to 0.

### C-20261121-2 · 2026-11-21 · 0.31.0: rigid_shape_drift (report-only)
- because: user request (books round 7, track 74: Thomas and Johnston, The Illusion of Life, PDF p. 466, Doorknob)
- files: pxw.py (`_rigid_drift`, `gates`), tests/test_pxw.py (TestRound2Gates, 1 test), pixelwright-animate
  references/brief.md (regions table) and references/timing-and-gates.md (Timing), plugin.json, pxw.py VERSION
- A region marked `"rigid": true` used as a part: gates report the frames where no whole-pixel offset brings back
  all its still pixels with the same bounding box. Key added only when it fires; sheets and pass unchanged.

### C-20261121-1 · 2026-11-21 · 0.30.0: dead_hold, cycle_same_silhouette, sound_before_contact; in-between ladder
- because: user request (books round 7, track 65: Blair, Cartoon Animation pp. 109, 144, 198; Thomas and Johnston,
  The Illusion of Life pp. 62-63, 66), L-096
- files: pxw.py (`gates`), tests/test_pxw.py (TestRound2Gates, 3 tests), pixelwright-animate SKILL.md (step 3
  reported numbers) and references/timing-and-gates.md (Timing; Engines sound note), plugin.json, pxw.py VERSION
- Report-only keys added to gates.json only when they fire, so sheets and passing gates are unchanged: a run of
  more than 8 identical frames in a non-loop, short loops whose neighbouring frames share a silhouette, and a
  sound frame set before the contact frame. Timing gains the in-between-by-intent ladder and the moving hold.

### C-20261120-2 · 2026-11-20 · 0.29.0: chroma key with spill clamp in `pxw.py bg`
- because: user request (technique harvest, web games: adopt-partly verdict on github.com/Waleee7/peach-dash, MIT;
  method written fresh from our notes, no code copied), L-095
- files: pxw.py (`chroma_key`, `KEYS`, `bg --key/--ramp`, recipe `background: {"key", "ramp"}`),
  tests/test_make.py (TestChromaKey, 5 tests on drawn fixtures), pixelwright-make SKILL.md and
  references/recipe.md, plugin.json, pxw.py VERSION; CHANGELOG's entry-shape line restored (lost in 0.23.0)
- Opt-in: without `--key` the border flood fill is unchanged and every output is byte-identical. With `--key`,
  alpha comes from the key channel's excess over the others (G - max(R,B) on green, min(R,B) - G on magenta):
  binary at the midpoint of 35..90 by default, soft between them with `--ramp`; kept pixels with a positive
  excess have it subtracted from the key channels (spill clamp). Tests: no kept pixel where the key channel
  exceeds the others, silhouette within 1 px of the source, on green and magenta, binary and ramp.

### C-20261120-1 · 2026-11-20 · 0.28.0: action-inputs, first/last-frame stills on a floor strip
- because: user request (technique harvest script backlog, verdict #18: r/aigamedev post 1x8m8ly by
  u/FutureTechPilot; ideas only, written fresh from our notes)
- files: pxw.py (new `action-inputs` command: `cmd_action_inputs`, `_sprite_cut`, `VIDEO_SIZES`),
  tests/test_make.py (TestActionInputs, 3 tests), pixelwright-animate SKILL.md (model-effects pointer) and
  references/model-effects.md (Character actions from a video model), plugin.json, pxw.py VERSION
- Opt-in: a new command only; every existing output is byte-identical. From one stance sprite (and an optional
  end pose) it writes the first and last frames at an H3 size or WxH (multiple of 32): whole-number nearest
  scale, feet on one ground line at the centre, a darker floor strip across the width, a sidecar with the prompt
  line, and a key-overlap gate (exit 1 when the sprite wears the background or strip colour).

### C-20261119-5 · 2026-11-19 · 0.27.0: cadence_mixed, contact and sound frames, Williams timing rules
- because: book learnings round 6 (Williams, The Animator's Survival Kit, expanded ed. 2009, pp. 79, 92-97, 109,
  294, 301), L-094
- files: pxw.py (`_step_cadence`, `_cadence_mixed`, gates `cadence_mixed`, `contact_frame`/`sound_frame`),
  tests/test_pxw.py (two TestRound2Gates tests), pixelwright-animate SKILL.md (step 3 report-only numbers),
  references/timing-and-gates.md (mixed cadence, walk beats, too-fast fix, which frame takes the sound) and
  references/effects.md (hits), plugin.json, pxw.py VERSION
- Report-only: sheets, frames and previews are byte-identical; gates.json gains `cadence_mixed` only when a region
  on twos touches one on ones, and `contact_frame`/`sound_frame` only when the brief names `contact_frame`. The old
  "sound on the flash frame" rule now applies to flash-led events; hard contacts take contact + 1 (L-094).

### C-20261119-4 · 2026-11-19 · 0.26.0: hue-shifted ramps and the ramp_chalky check
- because: book learnings round 6 (Pickard et al., Color & Light, 3dtotal 2021, pp. 46-48, 101-102), L-093
- files: pxw.py (new `ramp` command: `hue_ramp`, `ramp_report`, `oklab_to_rgb`), tests/test_make.py (TestRamp),
  pixelwright-make SKILL.md (Step 4) and references/recipe.md (Commands), plugin.json, pxw.py VERSION
- Opt-in: a new command only; every existing command and recipe output is byte-identical.

### C-20261119-3 · 2026-11-19 · 0.25.0: elastic grid snap, Atkinson dither, sprite stack, colour cycle
- because: user request (technique harvest pa20, p7, p14, p16)
- files: pxw.py (`_cut_profile`, `_walk_cuts`, `snap_grid(elastic=)`, `snap --elastic auto|on|off`, recipe
  `snap.elastic`; `DIFFUSION` kernel table behind `_fs_dither`, `--dither atkinson`; new `stack` command
  (`stack_sprite`, `_slices`); anim effect `cycle` (fx_cycle)), tests/test_make.py (TestElastic jitter, drift and
  CLI; TestStack; test_atkinson_dither_is_quieter_than_fs), tests/test_pxw.py
  (test_cycle_steps_colours_along_the_ramp_inside_the_region), pixelwright-make SKILL.md (snap checks, Hand-offs)
  and references/recipe.md, pixelwright-animate SKILL.md and references/effects.md (`cycle` row), plugin.json,
  pxw.py VERSION
- Credits: elastic cut walk adapted from Sprite Fusion Pixel Snapper by Hugo Duprez (MIT),
  https://github.com/Hugo-Dz/spritefusion-pixel-snapper (perfectPixel by theamusing, MIT, was compared and not
  adopted). Atkinson error-diffusion option inspired by sedthh/pyxelate (MIT), https://github.com/sedthh/pyxelate.
  Sprite stack and colour cycle: ideas from Pixel-Composer by Tanasart (MIT); no code copied from any of them.
- Output change: `snap` and `make` now walk each cell edge (grid "elastic") when either axis coherence is under 0.7
  and the scale is over 2; such images (jittered or drifting upscales) snap differently than in 0.24.0, recovering
  the native size where the uniform grid lost cells. `--elastic off` (recipe `"elastic": "off"`) restores the 0.24.0
  output. The snap JSON gains `grid` (and `cut_widths` when elastic). FS dither output is byte-identical (same taps
  and divisor, now from a table). Every other output is unchanged.

### C-20261119-2 · 2026-11-19 · 0.24.0: sparks bounce off a floor; pixelfx hand-off
- because: user request (technique harvest pa20, p5)
- files: pxw.py (fx_sparks `floor` and `bounce` keys), tests/test_pxw.py (test_sparks_floor_bounce_optional),
  pixelwright-animate references/effects.md (sparks row), SKILL.md (Fallback: standalone fire, explosion and pickup
  sprites go to patch-gg/pixelfx, then pxw make and gate), plugin.json, pxw.py VERSION
- Credits: patch-gg/pixelfx (MIT) for the particle sim idea (ground bounce with restitution); no code copied.
  With `floor` set, sparks are step-integrated and reflect (vy * -bounce, vx * 0.7). Without it the closed form
  runs unchanged, so existing sheets stay byte-identical.

### C-20261119-1 · 2026-11-19 · 0.23.0: RotSprite rotate, FS dither, ramps, palette sort, tilesets, sheet tags, thick outlines, onion skin
- because: user request (technique harvest pa20), R-20261119-1
- files: pxw.py (load_palette JASC fix; new `rotate` and `tileset` commands; `palette --dither fs
  --dither-strength --sort`; `swap --ramp`, `swap --step --mask --palette`; `clean --outline-width --outline-shape
  --inside`; `anim --extrude --tag --sort`; review page canvas player with frameTags playback and an onion-skin
  toggle), tests/test_make.py (TestPa20, 10 tests), skills/pixelwright-make/SKILL.md (Hand-offs),
  references/recipe.md (Commands), pixelwright-animate references/model-effects.md and brief.md (review-extra),
  RESEARCH.md, plugin.json, pxw.py VERSION
- Credits: Pixelorama (MIT), Aseprite's MIT-licensed render code and file spec, Piskel; ideas only, no code copied.
  JASC `.pal` files no longer crash (the `JASC-PAL` header was parsed as a hex colour). Output changes: `palette`
  now reports and writes its `--gpl` dark to light (`--sort luma`, the default; was the found order). `anim` sheets
  and JSON are identical at `--extrude 0` without `--tag`. Every other existing output is byte-identical; the 1 px
  outline path is unchanged without the new flags. fx_rotate inside `anim` briefs keeps its 4x supersample (not
  switched to RotSprite, so existing sheets stay reproducible).

### C-YYYYMMDD-n · date · one-line summary`, then `because:` (IDs or "user request"), `files:` (file and section), and a sentence on what changed. Cite section headings, not line numbers.

### C-20261118-3 · 2026-11-18 · 0.22.0: `pxw.py shadow` (drop shadow + feet anchor) and the colour-match note
- because: user request (technique harvest D2 SpriteCast, owed shadow/anchor export and colour match)
- files: pxw.py (new `shadow` command), tests/test_make.py (ShadowTest), skills/pixelwright-make/SKILL.md (Step 3),
  references/recipe.md (Commands), plugin.json, pxw.py VERSION
- `shadow` writes a soft or pixel drop-shadow sprite and an anchor JSON (lowest opaque row centre, pixel and
  normalized, Phaser/Godot/Unity values). Colour match is the existing `palette` with `from:`; documented, no new
  step. Existing commands unchanged.

### C-20261118-2 · 2026-11-18 · 0.21.1: non-square output cells note for pixel type
- because: user request (technique-harvest book round 20, Schlomer, *Typographic Knitting*; book rule, unverified on our tools)
- files: skills/pixelwright-make/references/pixel-type.md (Drawing, new Non-square output cells),
  skills/pixelwright-make/SKILL.md (pixel type line), plugin.json, pxw.py VERSION
- Docs only; no command output changed. Measure the cell aspect, stretch the template by whole cell blocks, treat
  grey edge pixels as dither; the knitting book is cited as support for the odd-stem rule.

### C-20261118-1 · 2026-11-18 · 0.21.0: walk/combat sheet route and `dirs --grid 6x4`
- because: user request (technique harvest D9 civitai 3046939, GPU-tested 2026-11-18: adopt-partly)
- files: skills/pixelwright/SKILL.md (Route), skills/pixelwright-make/SKILL.md (Step 1, Hand-offs), pxw.py (`dirs
  --grid 6x4`), tests/test_make.py (test_dirs_6x4_sheet), plugin.json, pxw.py VERSION, CHANGELOG.md (two stray
  Latin-1 middle dots in C-20261111-2 re-encoded as UTF-8)
- Hub row: comfyui-gen's boogu-walk-sheet, then a forced `snap --scale 4 --offset 0,0` (auto snap missed the soft
  4x grid on 4/4 sheets), bg, palette, and `dirs --grid 6x4`, which cuts 24 RGBA frames of 32x48 and reports each
  row's walk baselines (the real D9 sheet: 46/44/46 in every row). 3x3 and 2x2 output is unchanged.

### C-20261117-2 · 2026-11-17 · 0.20.0: `anim --slots` (ten characters from one clip) and the `overlap` gate
- because: user request (technique harvest D1 r/aigamedev 1xsvbmr, D2 SpriteCast), both GPU-tested 2026-11-17
- files: pxw.py (`anim --slots/--align-feet/--find-loop`, new `overlap` command), tests/test_pxw.py (SlotsTest),
  tests/test_make.py (OverlapTest), skills/pixelwright-animate/SKILL.md (Fallback), references/model-effects.md
  (Ten characters from one clip), skills/pixelwright-make/SKILL.md (Step 3), references/recipe.md (Commands)
- `anim --slots CxR` splits one i2v clip of a character sheet into slots, keys each from its own border colour,
  refuses a slot whose character overlaps the key or whose feet jump, aligns feet and centre and keeps the
  smoothest loop window. On the real H3 clip: 9 of 10 slots clean, the green frog refused. `overlap` scores a
  repaint's silhouette against its guide (raw and bbox-fitted IoU; warn < 0.85, fail < 0.70): the depth-only table
  (0.08) fails, barrel and crate pass. Existing `anim` output is unchanged without `--slots`.

### C-20261117-1 · 2026-11-17 · 0.19.3: code-drawn cost baseline; skeletal-sprite route noted
- because: R-20261117-1; user request (technique harvest D8, D4)
- files: skills/pixelwright/SKILL.md (Route, code-drawn row), RESEARCH.md, plugin.json, pxw.py VERSION
- Docs only; no command output changed.

### C-20261114-1 · 2026-11-14 · 0.19.2: raised descenders or a taller cell for lowercase pixel type
- because: user request (technique-harvest book round 16, Wagner *From ASCII Art to Comic Sans*, ch. 4)
- files: skills/pixelwright-make/references/pixel-type.md (Drawing), plugin.json, pxw.py VERSION
- Docs only; no command output changed.

### C-20261113-1 · 2026-11-13 · 0.19.1: pose from a mannequin render (Qwen-Image-Edit-2511, AnyPose fix)
- because: R-20261113-1; user request (technique-harvest, r/StableDiffusion 1pw1s08, GPU-tested 2026-11-12d)
- files: skills/pixelwright-animate/references/model-effects.md (Pose from a mannequin render), RESEARCH.md,
  plugin.json, pxw.py VERSION
- Docs only; no command output changed.

### C-20261112-3 · 2026-11-12 · 0.19.0: `pxw.py font` (atlas to TTF) and the Ref2Font route row
- because: R-20261112-2; user request (technique-harvest, r/StableDiffusion 1qw83f5, GPU-tested 2026-11-12b)
- files: skills/pixelwright/scripts/pxw.py (font), skills/pixelwright-make/references/pixel-type.md (Atlas to font
  file), skills/pixelwright-make/SKILL.md (pixel type line), tests/test_make.py (TestFont), RESEARCH.md, plugin.json
- New command; fontTools is an optional import used by `font` only. Existing commands unchanged.

### C-20261112-2 · 2026-11-12 · 0.18.1: seasonal-overlays reference (roof-snow pilot, parked)
- because: L-091; user request (roof snow tabled, record what was learned)
- files: skills/pixelwright-make/references/seasonal-overlays.md (new), skills/pixelwright-make/SKILL.md (Seasonal overlays), LEARNINGS.md, plugin.json
- Docs only; no script changed.

### C-20261112-1 · 2026-11-12 · 0.18.0: `pxw.py dirs --grid 2x2` and the Klein 4B spritesheet LoRA route
- because: R-20261112-1; user request (technique-harvest, r/FluxAI 1qzbz0f, GPU-tested 2026-11-12)
- files: skills/pixelwright/scripts/pxw.py (dirs), skills/pixelwright-make/SKILL.md (Hand-offs),
  tests/test_make.py (PadDirs), RESEARCH.md, plugin.json
- `dirs` cuts a 2x2 four-view sheet into S, E, N, W (or `--names`) and reports repeated silhouettes; the 3x3
  default is unchanged. pixelwright-animate is at its 200-line budget, so the route lives in make only.

### C-20261111-2 · 2026-11-11 · 0.17.0: `pxw.py pad`/`unpad` for edit models, `pxw.py dirs` ring-sheet cutter
- because: R-20261111-2; user request (technique-harvest, r/aigamedev 1pa9ygr and 1tlidho, GPU-tested 2026-11-11)
- files: skills/pixelwright/scripts/pxw.py (pad, unpad, dirs), skills/pixelwright-make/SKILL.md (Hand-offs),
  tests/test_make.py (PadDirs), RESEARCH.md, plugin.json
- New commands only; every existing command's output is unchanged.

### C-20261111-1 · 2026-11-11 · 0.16.0: `pxw.py fit` console tile and colour budgets, `gameboy` palette
- because: R-20261111-1; user request (technique-harvest, r/aigamedev 1q4pgaa)
- files: skills/pixelwright/scripts/pxw.py (fit, PALETTES), skills/pixelwright-make/SKILL.md (Hand-offs), tests/test_make.py (CropTile), RESEARCH.md, plugin.json
- New command counts unique 8x8 tiles (flip-deduped with `--flip`), colours per tile and per attribute area against gb or nes targets and fails when over; existing commands unchanged.

### C-20261110-3 · 2026-11-10 · harvest.json: technique-harvest targets for this unit
- because: user request 2026-11-10: plugins store their own technique-harvest targets (evergreen 1.1.0 harvest.json)
- files: harvest.json (new)
- Data file only; no skill text or version changed.

### C-20261110-2 · 2026-11-10 · 0.15.0: `pxw.py anim --sheet RxC` cuts one model sprite sheet into frames
- because: R-20261110-1; user request (technique-harvest, r/aigamedev 1wbmvnm)
- files: skills/pixelwright/scripts/pxw.py (anim), skills/pixelwright-animate/references/model-effects.md, tests/test_pxw.py (Anim), RESEARCH.md, plugin.json, skills/pixelwright-animate/SKILL.md (Guards: two bullets joined to get back under 200 lines)
- Gutter search with an equal-split fallback and the sheet prompt; anim without `--sheet` is unchanged.

### C-20261110-1 · 2026-11-10 · 0.14.0: `pxw.py breathe` sleep loop from a prone frame
- because: L sleep loop from a death strip (2026-11-10)
- files: skills/pixelwright/scripts/pxw.py (breathe), skills/pixelwright-animate/SKILL.md (Sleeping characters), tests/test_pxw.py (Breathe), LEARNINGS.md, plugin.json
- New command, ported from a game's one-off script; on its nine people sheets the output matches the hand-made sleep rows pixel for pixel.

### C-20261109-5 · 2026-11-09 · 0.13.3: explosion pattern and engine game-feel layers (docs)
- because: R-20261109-4; user request
- files: skills/pixelwright-animate/references/effects.md (Patterns), skills/pixelwright-animate/references/timing-and-gates.md (Engines), RESEARCH.md, plugin.json, pxw.py VERSION
- Frame-by-frame explosion beats and a list of engine-side layers; no command output changes.

### C-20261109-4 · 2026-11-09 · 0.13.2: code-drawn route and craft rules (docs)
- because: R-20261109-3; user request (technique-harvest, r/aigamedev post 1xb3k2l)
- files: skills/pixelwright/SKILL.md (Route), skills/pixelwright-make/SKILL.md (Step 4: look), RESEARCH.md, plugin.json, pxw.py VERSION
- Untested route for small icons, tiles and UI drawn as palette-keyed grids, credited to claude-pxl (MIT); no command output changes.

### C-20261109-3 · 2026-11-09 · 0.13.1: character actions from a video model (docs)
- because: user request (technique-harvest #18, r/aigamedev post 1x8m8ly)
- files: skills/pixelwright-animate/references/model-effects.md (Character actions from a video model), plugin.json, pxw.py VERSION
- New untested guidance section, credited to the post; no command output changes.

### C-20261109-2 · 2026-11-09 · 0.13.0: `normals` writes normal maps for 2D lights
- because: R-20261109-2; user request
- files: skills/pixelwright/scripts/pxw.py (normals), skills/pixelwright-make/SKILL.md (Hand-offs), skills/pixelwright/SKILL.md (Route), tests/test_make.py (TestNormals), RESEARCH.md, plugin.json
- New command after Hugo-Dz/spritefusion-sprite-normals (MIT); no existing command changes output.

### C-20261109-1 · 2026-11-09 · 0.12.0: `anim` cleans an image model's effect GIF into one sheet
- because: L-090, R-20261109-1; user request
- files: skills/pixelwright/scripts/pxw.py (anim), skills/pixelwright-animate/SKILL.md (Effects from a model's animation), skills/pixelwright/SKILL.md (Route), tests/test_pxw.py (Anim), plugin.json
- New command; no existing command changes output.

### C-20261106-5 · 2026-11-06 · 0.11.0: `stack` on moving effects, `detached_pixels_late` on upgrades
- because: L-015, L-082
- files: skills/pixelwright/scripts/pxw.py (`_moving_source`, `_detached_pixels`, `gates`), references/effects.md, tests/test_pxw.py
- `shift`, `scroll` and `rotate` take `stack: true` to read the frame so far; briefs without it are unchanged. Upgrade strips report detached scraps and can cap them with `max_detached_pixels`; the threshold is not calibrated on real strips, so the cap is opt-in. The rafter half of L-082 already failed `drawn_outside_silhouette`; a test now holds it for `before`.

### C-20261106-4 · 2026-11-06 · Sfxwright, when installed
- because: user request
- files: skills/pixelwright/SKILL.md (Sfxwright, when installed)
- Hand sound effects to sfxwright when present and read its sounds.json; this plugin's own steps stay as the fallback.

### C-20261106-3 · 2026-11-06 · 0.10.2: `collapse` pit plans leave no dirt ghost of a fallen prop
- because: user request (a clay pit's shed, a coop and a tree left dirt in their own outlines, standing in the air)
- files: skills/pixelwright/scripts/pxw.py (collapse: `build_stump`, `build_base`), tests/test_pxw.py, plugin.json
- In a pit plan the dirt base covered every fallen pixel of the still, props included. Props are now left out of it; their debris lands on the floor as before. Plans without `walls: pit` render as in 0.10.1.

### C-20261106-2 · 2026-11-06 · 0.10.1: `collapse` leaves a fenced yard open
- because: user request (a ranch's rubble filled its whole fenced yard with dirt and failed the outside gate)
- files: skills/pixelwright/scripts/pxw.py (collapse: `_col_open_yard`, `_col_tidy`), tests/test_pxw.py, plugin.json
- The hole fill that stops grass showing through a heap also filled any hole the fence enclosed. Holes the still already had that are at least 9 px across now stay open; thinner gaps fill as before, so buildings without a yard render byte for byte as in 0.10.0.

### C-20261106-1 · 2026-11-06 · 0.10.0: `collapse` command for rubble, collapse and clear strips
- because: L-088; user request
- files: skills/pixelwright/scripts/pxw.py (collapse), tests/test_pxw.py, skills/pixelwright-animate/SKILL.md, LEARNINGS.md, plugin.json
- One seeded shard simulation gives the rubble still, a collapse strip opening on the still and resting on the rubble, a clear strip, and burnt versions. `--clear-to` ends the clear strip on the next strip's first frame. Gates check the joins, that the heap settled, that it really fell, and that it rests as one piece. No existing command changes output.

### C-20261105-2 · 2026-11-05 · frames no longer crashes on an empty weld step
- because: L-085
- files: skills/pixelwright/scripts/pxw.py (_drones_at, puff sources), tests/test_pxw.py, LEARNINGS.md

### C-20261105-1 · 2026-11-05 · 0.9.2: learnings consolidated, 83 active to 10
- because: consolidation due (83 > 25); L-ids below
- files: LEARNINGS.md, LEARNINGS-ARCHIVE.md (new), skills/pixelwright-animate/references/effects.md (Rules from use, Natural construction, Model rotate, table, track-order note), references/brief.md, skills/pixelwright-make/references/recipe.md (snap), TESTS.md (Case design), plugin.json, pxw.py (version)

Docs only; no effect or make output changes. The 0.9.1 entry shared the ID C-20261104-1 with 0.9.0 and is now C-20261104-2. brief.md cited L-046 for `display: full`; it is L-052. effects.md said every later track sees earlier pixels, which `shift`, `scroll` and `rotate` do not.
Promoted: L-001, L-002, L-003, L-004, L-005, L-006, L-007, L-008, L-009, L-010, L-011, L-012, L-014, L-015, L-018, L-023, L-030, L-031, L-034, L-036, L-037, L-038, L-039, L-040, L-041, L-042, L-043, L-044, L-049, L-052, L-053, L-054, L-055, L-056, L-057, L-058, L-059, L-060, L-061, L-062, L-063, L-064, L-065, L-066, L-067, L-069, L-070, L-071, L-072, L-073, L-074, L-075, L-076, L-077, L-080, L-081, L-082, L-084, L-086.
Retired or merged: L-017, L-019, L-020, L-021, L-024, L-025, L-026, L-035, L-045, L-046, L-047, L-048, L-068, L-079.
Edited, still active: L-016 (takes L-019), L-027 (takes L-021, L-024), L-028, L-029 (test path), L-085 (reproduced on 0.9.1; Scope and Status added).
Survivors that took merged rules: L-023 (L-020, L-026), L-036 (L-035), L-069 (L-068), L-078 (L-079).

### C-20261104-2 · 2026-11-04 · 0.9.1: `roofFaces` frames a complex roof one face at a time
- because: L-086 (user report)
- files: pxw.py (natural site rafters), pixelwright-animate SKILL.md, tests, LEARNINGS.md

A hipped, L-shaped or courtyard roof gets its ridge, rafters and laths per traced face instead of one eave and ridge grid.
### C-20261104-1 · 2026-11-04 · 0.9.0: pixel type reference from Arcade Game Typography
- because: user request (pre-approved book changes); the plugin had nothing on fonts
- files: skills/pixelwright-make/references/pixel-type.md, skills/pixelwright-make/SKILL.md, plugin.json, pxw.py (version)

Grid, drawing, character set, physical size, scaling up. No new commands.

### C-20261103-4 · 2026-11-03 · 0.8.23: learning on old-roof scraps in upgrade strips
- because: L-082
- files: LEARNINGS.md, plugin.json, pxw.py (version)

Docs only: what to check in the last frames of a strip built with `before`, and the missing gate.

### C-20261103-3 · 2026-11-03 · 0.8.22: an upgrade's back footing, string, post and plates stand behind the old building
- because: L-081 (user report)
- files: skills/pixelwright/scripts/pxw.py (`_site_items`, `fx_site`, `VERSION`), tests/test_pxw.py, LEARNINGS.md (L-081), .claude-plugin/plugin.json
Site pieces on the B corner and the R-B and B-L edges are tagged as back and drawn before the old still; front pieces still draw over it.

### C-20261103-2 · 2026-11-03 · 0.8.21: upgrades build over the old level; the scaffold's back half stands behind it
- because: L-081 (revised: user request)
- files: skills/pixelwright/scripts/pxw.py (`fx_site`, `_site_old`, `SITE_TIMELINE`, `VERSION`), skills/pixelwright-animate/SKILL.md, tests/test_pxw.py, LEARNINGS.md (L-081), .claude-plugin/plugin.json
No teardown: the old still stays inside the new silhouette until the new work covers it, what sticks out past it is wiped from the ground up over `wipe`, and the scaffold's back half draws behind the old building. `demolish` is gone.

### C-20261103-1 · 2026-11-03 · 0.8.20: upgrade strips (`before`: the old level comes down, the new one rises)
- because: L-081
- files: skills/pixelwright/scripts/pxw.py (`fx_site`, `_site_old`, `SITE_TIMELINE`, gates, `VERSION`), skills/pixelwright-animate/SKILL.md, tests/test_pxw.py, LEARNINGS.md (L-081), .claude-plugin/plugin.json
A natural plan's `before` (the previous level's still, same canvas) opens the strip on it and takes it down from the top over `demolish`, with a ragged edge, behind the scaffold; the gates allow its pixels and colours.

### C-20261102-4 · 2026-11-02 · 0.8.19: no scaffold on low or wide sites; buildings in a painted yard rise with the rim (docs only)
- because: L-080
- files: LEARNINGS.md (L-080), .claude-plugin/plugin.json, skills/pixelwright/scripts/pxw.py (`VERSION`)
Fenced yards and docks skip the scaffold; a building standing on a painted yard floor is part of the rim, not a prop.

### C-20261102-3 · 2026-11-02 · 0.8.18: fill a dark opening by fading its rim inward (docs only)
- because: L-078, user request
- files: LEARNINGS.md (L-078), .claude-plugin/plugin.json, skills/pixelwright/scripts/pxw.py (`VERSION`)
A dark opening gets its rim's own colours fading into black with depth, not a drawn back wall or pattern.

### C-20261102-2 · 2026-11-02 · 0.8.17: a changed still re-makes every strip and review media resting on it (docs only)
- because: L-077, user request
- files: skills/pixelwright-animate/SKILL.md (natural plans), LEARNINGS.md (L-077), .claude-plugin/plugin.json,
  skills/pixelwright/scripts/pxw.py (`VERSION`)
After a still changes, every strip whose rest frame it is and every GIF or page showing them is re-made and re-shown in
the same change.

### C-20261102-1 · 2026-11-02 · 0.8.16: a still showing the working state gets a cold idle still (docs only)
- because: L-076
- files: skills/pixelwright-animate/SKILL.md (natural plans), LEARNINGS.md (L-076), .claude-plugin/plugin.json,
  skills/pixelwright/scripts/pxw.py (`VERSION`)
A lit still is the active loop's base; the idle tile and the construction strip end on a cold still grafted from an
image edit in the still's own colours.

### C-20261101-3 · 2026-11-01 · 0.8.15: fires lit last, stack mouths with their rim (docs only)
- because: L-075
- files: skills/pixelwright-animate/SKILL.md (natural plans), LEARNINGS.md (L-075), .claude-plugin/plugin.json,
  skills/pixelwright/scripts/pxw.py (`VERSION`)
A building's fire stays dark until it stands; a stack mouth is laid with its rim; a pit's water comes after its ring.

### C-20261101-2 · 2026-11-01 · 0.8.14: stone buildings and small structures (docs only)
- because: L-074
- files: skills/pixelwright-animate/SKILL.md (natural plans), LEARNINGS.md (L-074), .claude-plugin/plugin.json,
  skills/pixelwright/scripts/pxw.py (`VERSION`)
How to build an all-stone building without rafters or a roof frame, and a small well without a scaffold, from the
existing log and pit orders.

### C-20261101-1 · 2026-11-01 · 0.8.13: props one at a time, `propGround` per prop
- because: L-073
- files: skills/pixelwright/scripts/pxw.py (`fx_site`, `SITE_KEYS`, `VERSION`), skills/pixelwright-animate/SKILL.md
  (pit order), tests/test_pxw.py, LEARNINGS.md (L-073), .claude-plugin/plugin.json
`"propOrder": "each"` raises a pit plan's props in list order, each over its own slice of the timeline; `"propGround"`
takes a list of prop names to leave empty while the others show grown ground.

### C-20261030-6 · 2026-10-30 · 0.8.12: `propGround: "clear"` for a fenced yard
- because: L-072
- files: skills/pixelwright/scripts/pxw.py (`fx_site`, `SITE_KEYS`, `VERSION`), skills/pixelwright-animate/SKILL.md
  (pit order), tests/test_pxw.py, LEARNINGS.md (L-072), .claude-plugin/plugin.json
A pit plan can leave a waiting prop empty instead of growing the ground into it: a yard's floor is bare, so the grown
ground was faint edge pixels stretched into columns.

### C-20261030-5 · 2026-10-30 · 0.8.11: pit props only where they stand against the sky
- because: L-071
- files: skills/pixelwright-animate/SKILL.md (pit order), LEARNINGS.md (L-071), .claude-plugin/plugin.json,
  skills/pixelwright/scripts/pxw.py (`VERSION`)
Docs only: a prop over a lumpy floor streaks while it waits, so frames and ladders lying on the floor go with it.

### C-20261030-4 · 2026-10-30 · 0.8.10: adding a part to a still that already has strips
- because: user request, L-070
- files: skills/pixelwright-animate/SKILL.md (rules), LEARNINGS.md (L-070), .claude-plugin/plugin.json,
  skills/pixelwright/scripts/pxw.py (`VERSION`)
Docs only: lift the part from a sibling sprite with a saturation mask, put its rectangle in the region it rests on,
and re-make every strip from the new still instead of stamping frames.

### C-20261030-3 · 2026-10-30 · 0.8.9: a square scaffold for square buildings, lighter planking
- because: user request, L-069
- files: skills/pixelwright/scripts/pxw.py (`_scaffold`, `SCAFFOLD_SHAPES`, silhouette gate),
  tests/test_pxw.py (walls scaffold test), skills/pixelwright-animate/SKILL.md (Step 2), LEARNINGS.md (L-069),
  .claude-plugin/plugin.json
`"scaffold": "walls"` follows the ground diamond with a pole on every corner and stops at the eaves; both shapes now
lay a plank deck only at every second ledger, with ledgers 9 px and poles about 26 px apart, instead of boarding
the front.

### C-20261030-2 · 2026-10-30 · 0.8.8: review --link
- because: user request (link the pick page to the questions inbox)
- files: skills/pixelwright/scripts/pxw.py (`review_page`, `review` arguments), tests/test_pxw.py (`test_review_links`),
  skills/pixelwright-animate/SKILL.md (review), .claude-plugin/plugin.json
`pxw.py review --link URL LABEL` (repeatable) adds escaped links at the top of the review page.

### C-20261030-1 · 2026-10-30 · 0.8.7: a round scaffold for natural construction
- because: user request, L-068
- files: skills/pixelwright/scripts/pxw.py (`_scaffold`, `fx_site`, `SITE_TIMELINE`, `SITE_KEYS`, silhouette gate),
  tests/test_pxw.py (ring scaffold test), skills/pixelwright-animate/SKILL.md (Step 2), LEARNINGS.md (L-068),
  .claude-plugin/plugin.json
`"scaffold": "ring"` raises a ring of poles, ledgers and front boards first, builds behind it, and takes it down from
the top; the silhouette gate exempts only the scaffold's own pixels.

### C-20261029-1 · 2026-10-29 · 0.8.6: the pit build order for dug sites
- because: L-067
- files: skills/pixelwright/scripts/pxw.py (`fx_site`, `_site_built`, `_site_geometry`, `_nearest_under`, natural plan
  keys, `wood` selector, region `polys`), tests/test_pxw.py (pit test), skills/pixelwright-animate/SKILL.md (Step 2),
  LEARNINGS.md (L-067), .claude-plugin/plugin.json
`"walls": "pit"` digs the floor from the centre, lays the rim round from the front corner, then raises props bottom up,
each prop showing the ground under it until it goes up. A region may list several polygons (`polys`).

### C-20261028-1 · 2026-10-28 · 0.8.5: chimneys on the roof stay in the roof polygon
- because: L-066 (refines L-056)
- files: LEARNINGS.md (L-056 rule, L-066), skills/pixelwright/scripts/pxw.py (VERSION), .claude-plugin/plugin.json
Docs only: notch a chimney out of the roof only when it reaches the ground.

### C-20261026-2 · 2026-10-26 · 0.8.4: moving pixels no longer fail the flicker cap; fog and report caveats
- because: user request; wiki findings 10 to 12 in ai-docs/notes/2026-10-24-github-wiki.md
- files: skills/pixelwright/scripts/pxw.py (_pixel_moves, gates, VERSION), .claude-plugin/plugin.json,
  tests/test_pxw.py (TestRound2Gates), tests/test_make.py (TestRound2),
  skills/pixelwright-animate/SKILL.md (Step 3), skills/pixelwright-animate/references/timing-and-gates.md (Gates),
  skills/pixelwright-make/references/recipe.md (fog), ai-docs/
- Intentional report bug fix: the flicker check matches a travelling pixel across three frames even when it
  moves more than 1 px per frame. It allows a 1 px difference between incoming and outgoing steps; over clear
  sky it matches alpha, so a spark may change colour, and over opaque art it matches RGBA. `flicker_pixels`
  and `flicker_at` may shrink, and an animation capped with `max_flicker_pixels` may now pass. Unmatched motion
  can still count. No effect or make step changes; image bytes stay the same.
- `flicker_at` is documented as up to 8 unique `[x, y]` pairs in row order, without frame indices. Fog advice
  now warns that a high amount with a sparse palette can flatten a sprite to one colour while every gate
  passes. This is a caveat, with a regression fixture, rather than a new gate or a changed default.

### C-20261026-1 · 2026-10-26 · 0.8.3: log walls and plank roofs in natural plans; L-065
- because: L-065 (L-056 superseded for log-and-plank buildings)
- files: skills/pixelwright/scripts/pxw.py (SITE_TIMELINE, _site_geometry, _laid, _site_built, _site_items, fx_site,
  SITE_KEYS, _assemble_natural, VERSION), tests/test_pxw.py (sheet, cabin, built,
  test_natural_logs_lay_whole_courses_and_boards_from_the_front), skills/pixelwright-animate/SKILL.md (Step 2),
  skills/pixelwright-animate/references/effects.md (site row, Patterns), LEARNINGS.md (L-056 status, L-065),
  ai-docs/log.md, .claude-plugin/plugin.json
- A natural plan takes `"walls": "logs"` (`course` px: whole courses, the faces in turn, each log from the front
  corner out, the gable the same way, no corner posts or plates) and `"roofOrder": "boards"` (`board` px: boards side
  by side from the front rake, each whole from eave to ridge). Plans without them are unchanged.

### C-20261025-5 · 2026-10-25 · 0.8.2: open-sided buildings take the ordinary natural plan; L-064
- because: L-064 (and L-059 confirmed twice more)
- files: LEARNINGS.md (L-059 status, L-064), skills/pixelwright-animate/SKILL.md (Step 2: frames),
  ai-docs/log.md, skills/pixelwright/scripts/pxw.py (VERSION), .claude-plugin/plugin.json
- Docs only: the skill no longer suggests a posts-only reading for open-sided sheds; four of them passed every gate
  with the plain natural plan.

### C-20261025-4 · 2026-10-25 · 0.8.1: flicker-pixel and uneven-cadence reports, pixel-perfect arcs, timing rules from the books; L-063
- because: R-20261025-1 (R-P10 confirmed by Silber section 8.3 and Azzi p. 199; cadence from Computer Graphics:
  Principles and Practice section 18.2), L-063
- files: skills/pixelwright/scripts/pxw.py (gates, fx_arc, _pixel_perfect, VERSION), skills/pixelwright-animate/SKILL.md
  (Step 3), skills/pixelwright-animate/references/timing-and-gates.md (Timing),
  skills/pixelwright-animate/references/effects.md (arc row, Patterns), tests/test_pxw.py (TestRound2Gates),
  LEARNINGS.md (L-063), ai-docs/notes/2026-10-25-books-round2.md, .claude-plugin/plugin.json
- `gates.json` gains `flicker_pixels` (with `flicker_at`) and, when it applies, `cadence_uneven`; both are reported,
  not failed, unless a brief sets `max_flicker_pixels`. `arc` gains `perfect` (clean one-pixel bolts). Sheets and
  frames are byte-identical to 0.8.0 (the arc default was checked on 20 seeds). Timing rules: pop rows 2-3 px,
  faces out of shimmer, 3-frame loops, favour keys, steady steps; use-animation and effect beats in Patterns.

### C-20261025-3 · 2026-10-25 · 0.8.0: grid test against chance, enclosed holes, linear-light dither with a contrast cap, swap, pixel-perfect corners, fog, box downscale; L-061, L-062, R-20261025-1
- because: R-20261025-1 (three pixel-art books, Gonzalez and Woods, Computer Graphics: Principles and Practice and
  Gambetta, read 2026-10-25), L-061, L-062
- files: skills/pixelwright/scripts/pxw.py (detect_scale, snap_grid, _flood, remove_background, _linear, _nearest,
  quantise, load_palette, fix_corners, run_make, cmd_swap, cmd_palette, cmd_clean, cmd_bg, _downscale,
  _model_frames, usage, VERSION), skills/pixelwright-make/SKILL.md (description, Step 0, Choosing, Step 4,
  Hand-offs), skills/pixelwright-make/references/recipe.md (Recipe, Commands, How each step works, Rules from the
  books), skills/pixelwright-animate/references/effects.md (model_rotate `filter`), tests/test_make.py (TestRound2),
  tests/test_pxw.py (TestDownscale), RESEARCH.md (R-20261025-1), LEARNINGS.md (L-061, L-062),
  ai-docs/notes/2026-10-25-books-round2.md, README.md (Choices made), .claude-plugin/plugin.json
- Behaviour change: `snap` finds no grid where the edges are too few to tell a grid from chance (fewer than 8, or a
  coherence under 2.8/sqrt(edges)); a smooth JPEG render used to snap at scale 17 or 57 into mush. 304 real
  renders give the same scale as before. Everything else is new and opt-in, and default outputs are byte-identical
  (checked against 0.7.3 on random images for every dither pattern and the downscale): `background.holes`,
  `dither.space: linear` and `dither.max_step`, `clean.corners`, `fog`, the `swap` command and model_rotate's
  `filter: box`. The make skill gains the outline-by-background rule, the smallest-feature size rule, no dither on
  sprites that will move, sharing ramp ends before raising the budget, and the mirrored-light caveat.

### C-20261025-2 · 2026-10-25 · 0.7.3: trace natural roofs by hand; desync loops with a random first-frame hold; L-059, L-060
- because: L-059, L-060, L-056 (confirmed again)
- files: LEARNINGS.md (L-056 count, L-059, L-060), skills/pixelwright-animate/SKILL.md (Placement, Guards),
  skills/pixelwright/scripts/pxw.py (VERSION), .claude-plugin/plugin.json
- Docs only: the roof polygon of a natural plan is traced on a grid, not taken from a colour mask, and loops shared
  by many copies are put out of step by a random hold on frame 0 rather than a random start frame.

### C-20261025-1 · 2026-10-25 · 0.7.2: natural construction lines stay inside the finished silhouette; new gate; L-057, L-058
- because: user request (stray construction lines read as visual chatter), L-057, L-058, T-20261025-1
- files: skills/pixelwright/scripts/pxw.py (_site_items clip, _drop_specks, fx_site, SITE_KEYS, gates, VERSION),
  skills/pixelwright-animate/SKILL.md (Placement, Step 3 gates, Guards), skills/pixelwright-animate/references/effects.md
  (site row), tests/test_pxw.py (test_natural_site_lines_stay_inside_the_finished_silhouette), TESTS.md
  (T-20261025-1), LEARNINGS.md (L-057, L-058), .claude-plugin/plugin.json
- Site elements draw only on the part of the finished building that explains them, leftover specks are dropped, and
  a `site` animation now fails when any frame draws where the still is empty (`drawn_outside_silhouette`). `clip:
  false` keeps the old full lines.

### C-20261024-8 · 2026-10-24 · 0.7.1: natural construction needs a roof of a different material than the walls; L-056
- because: L-056
- files: LEARNINGS.md (L-056), skills/pixelwright-animate/SKILL.md (Placement), skills/pixelwright/scripts/pxw.py
  (VERSION), .claude-plugin/plugin.json
- A guard on choosing buildings for a natural plan: trace the eave as a material change at 8x first, and set aside
  buildings whose walls and roof are one material.

### C-20261024-7 · 2026-10-24 · 0.7.0: natural construction (`assemble` plan `"vocabulary": "natural"`, `site` effect); L-055
- because: user request (a construction strip for a painted village building, approved by its owner), L-053, L-055
- files: skills/pixelwright/scripts/pxw.py (fx_site and helpers, _assemble_natural, cmd_assemble, usage, VERSION),
  skills/pixelwright-animate/references/effects.md (effects table, Patterns), skills/pixelwright-animate/SKILL.md
  (Placement), tests/test_pxw.py (test_natural_assemble_builds_up_from_the_ground_and_ends_on_still,
  test_natural_assemble_needs_the_geometry), TESTS.md (T-20261024-5), LEARNINGS.md (L-055), .claude-plugin/plugin.json
- A second construction vocabulary beside crane, drone and trolley: a timber-framed building raised on site from its
  ground diamond, ported from a project script whose 30-frame strip it reproduces byte for byte. Site colours fall
  back to the whole still's when a material (grey stone) is absent, instead of invented greys.

### C-20261024-6 · 2026-10-24 · Eval case outcome-make-3 (a real model render); outcome-make-1 copies only its input; no version change
- because: T-20261024-4, L-049, L-054
- files: evals/evals.json (outcome-make-1 prompt and files, outcome-make-3), evals/fixtures/outcome1_fixture.py,
  evals/fixtures/outcome3_fixture.py, evals/check_make_real.py, tests/test_make.py
  (test_real_model_render_comes_back_exactly), TESTS.md (T-20261024-4), LEARNINGS.md (L-054)
- outcome-make-3 is a Z-Image img2img render with the model's own shading and no stated size; make recovers it
  exactly, and so does a plain script, so it serves as a regression case, not a value case. outcome-make-1 now
  writes its input from embedded bytes instead of copying make_render.py and its checker into the run.

### C-20261024-5 · 2026-10-24 · 0.6.3: review items for paintings (`display: full`) and context cards (`kind: info`); L-052, L-053
- because: L-052 (ported from spritewright 0.5.1, which shipped after the fork), L-053
- files: skills/pixelwright/scripts/pxw.py (review_page, VERSION), skills/pixelwright-animate/references/brief.md
  (Review extra), tests/test_pxw.py (test_review_full_size_and_info_items), LEARNINGS.md (L-052, L-053),
  .claude-plugin/plugin.json
- A review item with `"display": "full"` shows its images at their own resolution, smoothly scaled, instead of the
  sprite's 3x pixel zoom; `"kind": "info"` shows text and images with a note and no buttons. Sprite items are
  unchanged.

### C-20261024-4 · 2026-10-24 · Eval case outcome-make-2 (fractional scale, palette from a set); no version change
- because: T-20261024-2 (outcome-make-1 too easy), T-20261024-3, L-049
- files: evals/evals.json (outcome-make-2), evals/fixtures/make_render_hard.py (builder, holds the truth),
  evals/fixtures/outcome2_fixture.py (the only file copied into a run), evals/check_make_hard.py, LEARNINGS.md
  (L-049), TESTS.md (T-20261024-3)
- A harder outcome case with a checker drawn in code. It still does not separate the arms (3/3 both); recorded as
  such, and the next case should use a real render.

### C-20261024-3 · 2026-10-24 · 0.6.2: a missing input prints a JSON error; `find_aw` reads `CLAUDE_CONFIG_DIR`; wiki-survey doc fixes
- because: user request (the wiki survey's open items 3, 4, 7 and 8 and the `find_aw` finding in
  ai-docs/notes/2026-10-24-github-wiki.md)
- files: skills/pixelwright/scripts/pxw.py (main, find_aw, VERSION, docstring), tests/test_make.py (TestErrors),
  skills/*/SKILL.md and AGENTS.md (the JSON-output sentence names argparse's usage text), pixelwright-make
  references/recipe.md (`--root` has no fallback; a written `clean` replaces the default), CHANGELOG (the 0.4.4
  entry's duplicate ID is now C-20261023-12), .claude-plugin/plugin.json
- A missing or unreadable input printed a traceback; it now prints `ok: false` with the error and exits 1. The make
  gate finds artwright in a `CLAUDE_CONFIG_DIR` install before `~/.claude`. Needs artwright 0.4.2 for an outlined
  sprite on transparent black to pass without `--scale`.

### C-20261024-2 · 2026-10-24 · 0.6.1: the make gate tells artwright the output is native (`--scale 1`)
- because: L-048, T-20261024-2
- files: skills/pixelwright/scripts/pxw.py (aw_pixel, VERSION), tests/test_make.py
  (test_artwright_is_told_the_output_is_native), LEARNINGS.md (L-048), TESTS.md (T-20261024-2),
  .claude-plugin/plugin.json; docs: pixelwright-make/SKILL.md (the .gpl holds the colours used; coherence can be
  absent), animate references (checked against sw.py), CHANGELOG (23 make tests), a project name generalised in
  CHANGELOG and LEARNINGS (wiki survey findings)
- On a small sprite artwright fitted a false grid and failed a make that matched its source pixel for pixel. Output
  pixels are unchanged; only the verdict differs. Needs artwright 0.4.1 for native shading ramps to pass as well.

### C-20261024-1 · 2026-10-24 · 0.6.0: spritewright becomes pixelwright; pixel creation (make) added
- because: user request (2026-10-24: "expand spritewright to handle pixel art as well as animation", released
  publicly as pixelwright; own plugin, `pxw.py` with an `sw.py` shim, own numpy grid snap), R-20261024-1
- files: skills/pixelwright/ (new hub SKILL.md; scripts/pxw.py, moved from skills/spritewright/scripts/sw.py),
  skills/pixelwright-make/ (new SKILL.md, references/recipe.md), skills/pixelwright-animate/ (the old spritewright
  skill renamed: name, description, Script line, `pxw.py` in the body and references; scripts/sw.py shim),
  tests/test_pxw.py (moved from test_sw.py, imports pxw), tests/test_make.py (new, 23 tests), tests/check_skills.py
  (pxw.py version, banner exemption), evals (make cases, make_render.py fixture, check_make_outcome.py),
  README.md, AGENTS.md, SECURITY.md, RESEARCH.md, evergreen.json, .claude-plugin/plugin.json, CI workflow
- New `pxw.py` commands: `make` (recipe pipeline with gates and artwright's `aw.py pixel`), `snap`, `bg`, `palette`,
  `clean`, `crop`, `tile`, `palettes`. Animation effects are byte-identical: the 32 frame builds of the animation
  test suite hash the same before and after the move. `PIXELWRIGHT_AW` is read, then `SPRITEWRIGHT_AW`.

### C-20261023-11 · 2026-10-23 · 0.5.0: `model_rotate` effect, `model` regions, `plane` on `rotate`; L-041 to L-043
- because: L-041, L-042, L-043, user request (port a game project's waterwheel prototype into spritewright)
- files: skills/spritewright/scripts/sw.py (fx_model_rotate and helpers, Sprite.region_mask, fx_rotate, gates,
  cmd_frames, VERSION), references/effects.md (table, Model rotate), references/brief.md (regions), SKILL.md (Parts
  from a 3D render), tests/test_sw.py (TestModelRotate, TestRotatePlane), LEARNINGS.md (L-041 to L-043),
  README.md (effect list), .claude-plugin/plugin.json
- `model_rotate` turns a painted part from a 3D render's ID and 16-bit pos passes, folding colours into one
  symmetry sector so the loop closes; output goes through the normal palette snap and gates, and render-size frames
  are written beside the sheet. A region can come from the ID pass (`model`). `rotate` takes an optional `plane`
  (T = A R A^-1). Reading the pos TIFF needs `tifffile`, imported only by this effect; nearest-point lookup and the
  image filters are numpy, so the core still needs only numpy and Pillow. Existing effects are byte-identical
  (`rotate` without `plane` keeps its old code path).

### C-20261023-10 · 2026-10-23 · Guard for a part going into an opening; L-039, L-037 recurrence
- because: L-039, L-037
- files: SKILL.md (Guards), LEARNINGS.md (L-039 new; L-037 evidence and helpful count)
- One Guards line from the Mine round 2: a part going into an opening moves on the track's axis, is clipped
  by the opening and darkened with depth, with a short wait inside.

### C-20261023-9 · 2026-10-23 · Guards for solid parts and small parts; L-037, L-038
- because: L-037, L-038
- files: SKILL.md (Guards), LEARNINGS.md (L-037, L-038; L-032 to L-036 redated to 2026-10-23, the day they were
  written)
- Two Guards lines from the batch 2 drafts: cut a solid object with a polygon minus the background, and read
  a 12x mask overlay before choosing rotate, shift or bend for a small part.

### C-20261023-12 · 2026-10-24 · 0.4.4: `external` keeps soft alpha with `soft: "keep"`; L-034, L-035
- because: L-034, L-035, user request (the art lead's batch 1 note on the Smoking Hut: "smoke still looks
  crappy")
- files: skills/spritewright/scripts/sw.py (fx_external, VERSION), references/effects.md (External),
  tests/test_sw.py (external soft keep), SKILL.md (Guards), LEARNINGS.md (L-034, L-035), .claude-plugin/plugin.json
- `external` hardened alpha at 128, so rising smoke pasted over clear sky became a hard cutout; `soft: "keep"` takes
  the sheet's alpha as it is. Without the flag nothing changes.

### C-20261023-8 · 2026-10-23 · 0.4.3: `behind: "grow"` texture-synthesis fill; L-030, L-031
- because: L-030, L-031, user request (the art lead's round 4 note on the Quarry: "the dirt it was on
  doesn't quite look like it blends in with the rest of the dirt")
- files: skills/spritewright/scripts/sw.py (_grow_fill, _behind, VERSION), references/effects.md (table, behind
  paragraph), tests/test_sw.py (behind grow), LEARNINGS.md (L-027 status, L-030, L-031), .claude-plugin/plugin.json
- A moved part's hole can now be filled with ground grown from the pixels around it (Efros-Leung, seeded, cached per
  part), for any effect that uses `behind`. Other modes are unchanged.

### C-20261023-7 · 2026-10-23 · 0.4.2: `bands` effect; `soft: "over"` on `shift` and `bend`; L-026 to L-029
- because: L-026, L-027, L-028, L-029, user request (the art lead's round 3 notes on the pilot: "imagine the
  blue cloth wraps around the loom and moves over it", "a little ghosting on the one to the left")
- files: skills/spritewright/scripts/sw.py (fx_bands, _place, fx_shift, fx_bend, EFFECTS, VERSION),
  references/effects.md (table), SKILL.md (description), tests/test_sw.py (bands, soft over), LEARNINGS.md,
  .claude-plugin/plugin.json
- `bands` moves soft brightness lines along a direction at sub-pixel speed and loops exactly at k = 1, so a painted
  cloth or belt can travel one way without a periodic texture. `soft: "over"` composites a moved part's
  semi-transparent pixels over what is under them. Without the new option, `shift` and `bend` are byte-identical.

### C-20261023-6 · 2026-10-23 · 0.4.1: `brighten` hotspot falloff; `review` refuses a busy port; L-023 to L-025
- because: L-023, L-024, L-025, user request (the art lead's round 2 notes on the pilot: "the hottest part
  of the oven is in the back ... the source of the rest of the reflected light")
- files: skills/spritewright/scripts/sw.py (fx_brighten, cmd_review, VERSION), references/effects.md (table),
  tests/test_sw.py (hotspot, busy port), LEARNINGS.md, .claude-plugin/plugin.json
- `brighten` takes an optional `hotspot`, `radius`, `floor` and `coreTint`, so light has a source and falls off;
  without them it is byte-identical. `review` binds its port exclusively and fails with a clear error when the port
  is taken, instead of silently sharing it with an older page on Windows.

### C-20261023-5 · 2026-10-23 · 0.4.0: `bend` and `brighten` effects, `behind: nearest`; L-017, L-019 to L-022
- because: L-017, user request (the art lead's notes on the pilot page: "intensify the inside of the oven",
  Weaver cloth sway approved)
- files: skills/spritewright/scripts/sw.py (fx_bend, fx_brighten, _behind nearest, EFFECTS, VERSION),
  references/effects.md (table, behind note), SKILL.md (description), tests/test_sw.py, LEARNINGS.md,
  .claude-plugin/plugin.json
- `brighten` multiplies a region's own colours (warm-weighted per channel) so painted fire glows without the
  flattening `pulse` causes; `bend` sways a hanging part about its anchor row; `behind: nearest` fills a vacated
  pixel from its row neighbour when there is no plate. Existing effects are byte-identical.

### C-20261023-4 · 2026-10-23 · 0.3.0: machine dust, ragged eased welds, drone trails; `arc`, `drone`, `cart` effects; L-008, L-009
- because: L-008, L-009, user request (Mark's redo notes on a game project's batch 1 page)
- files: skills/spritewright/scripts/sw.py (fx_assemble and helpers, cmd_assemble, fx_dust lumpy, fx_arc, fx_drone,
  fx_cart, gates), references/effects.md (table, Patterns), SKILL.md (description), tests/test_sw.py, LEARNINGS.md
- `assemble` ramps a power-on `dust` track up from 0 (lumpy) instead of holding it at full strength, draws dust puffs
  where machines work near the ground (gone before the rest frame), welds with a ragged eased front and a gliding
  torch drone, and gives drones motion trails. New effects: `arc` (electric crackle), `drone` (work drone on a path
  with a torch), `cart` (ground cart with a crate).

### C-20261023-3 · 2026-10-23 · 0.2.0: `assemble` effect and command (realistic construction); L-007
- because: L-007, user request (Mark: "closer to real life with drones, cranes and trollies putting everything into place")
- files: skills/spritewright/scripts/sw.py (fx_assemble, cmd_assemble, gates allow machine colours),
  skills/spritewright/SKILL.md (Step 2 placement), references/effects.md (table, Patterns), tests/test_sw.py, LEARNINGS.md
- A placement sheet's construction frames now come from a plan of parts, each arriving by crane, drone, trolley,
  telescope, hinge or on-site weld, with the machines drawn in a fixed small palette; anything an earlier track
  draws outside the silhouette waits until the last part is in; `dropTracks` removes a power-on motion the
  assembly replaces. `buildup` stays for compatibility.

### C-20261023-2 · 2026-10-23 · Review page reads older gates files and skips a take's unchanged sheets; L-006
- because: T-20261023-2, user request (move the building pilot's review page onto sw.py)
- files: skills/spritewright/scripts/sw.py (review_items), tests/test_sw.py, LEARNINGS.md
- `review` accepts gates files that say `cardId` and lack `frames`, and leaves out a take's sheet that is byte-identical
  to the base `out/` sheet, so a build take shows only the animation it changed. L-006 (palette snap flattens a pulse;
  give a flare 3 to 4 graded hot colours) was written by an A/B run of the skill and kept: it matches what the run saw.

### C-20261023-1 · 2026-10-23 · Created as an evergreen unit
- because: user request
- files: README.md, RESEARCH.md, LEARNINGS.md, evergreen.json (skills: also TESTS.md and evals/evals.json)
- Initial version. Tier `moderate`, interval 30d. See R-20261023-1 for the research basis; the first test run, for a skill, is logged in TESTS.md.
