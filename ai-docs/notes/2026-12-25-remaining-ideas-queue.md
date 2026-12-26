# Remaining ideas from Retro Diffusion: work queue

Worked by ai-docs/plans/2026-12-25-remaining-ideas-continue-prompt.md, top to bottom. An item no longer waits for a
project: build it, or rule it out by measurement. State is `open`, `shipped <version>`, `ruled out` or `moved to <plugin>`,
each with its date and a link to the note.

| # | Item | State |
|---|---|---|
| 1 | `snap` halves finished sprites | shipped 1.48.2, 2026-12-25 ([note](2026-12-25-finished-sprites-measured.md)) |
| 2 | `snap` on plain drawings after a smooth enlargement | shipped 1.49.1, 2026-12-25 ([note](2026-12-25-plain-enlarged-measured.md)) |
| 3 | `snap` on warped and drifting grids | shipped 1.50.0, 2026-12-25 ([note](2026-12-25-bent-grids-measured.md)) |
| 4 | Leftovers: `tilecheck` false seam, `halo` two-pixel rim, `tilevary --mask` with a real model, hanging wiki check | shipped 1.50.1, 2026-12-25 ([note](2026-12-25-leftovers-measured.md)) |
| 5 | UI kit cutter | shipped 1.51.0, 2026-12-25 ([note](2026-12-25-ui-kit-measured.md)) |
| 6 | Hex tiles | shipped 1.52.0, 2026-12-25 ([note](2026-12-25-hex-tiles-measured.md)) |
| 7 | Colours and mood from a reference picture | ruled out, 2026-12-25 ([note](2026-12-25-mood-measured.md)) |
| 8 | Material maps | shipped 1.54.0, 2026-12-25, without depth ([note](2026-12-25-material-maps-measured.md)) |
| 9 | Clean-edge rotation against `rotate` | ruled out, 2026-12-25 ([note](2026-12-25-rotation-measured.md)) |
| 10 | Ramps ordered by touching colours | shipped 1.53.0, 2026-12-25 ([note](2026-12-25-touching-ramps-measured.md)) |
| 11 | 3 x 3 sheet of figures that face the centre | covered by `dirs --names`, one line in the skill, 1.53.0, 2026-12-25 |
| 12 | For other plugins: comfyui-gen, polywright, cinewright | done, 2026-12-25: mask check and job ledger in comfyui-gen; long captions ruled out for cleaner pixels; the stepped clock went into threewright 1.48.1 ([note](2026-12-25-other-plugins-measured.md)) |
| 13 | `snap` takes sheets of native sprites for enlarged ones | shipped 1.54.2, 2026-12-25 ([note](2026-12-25-sheets-measured.md)) |
| 14 | `load_palette` ends in a traceback on a file that is no colour list | shipped 1.54.3, 2026-12-25; it also lost the first colour after a byte order mark |
| 15 | `snap` finds no grid on generated interface sheets without `--scale` | ruled out, 2026-12-26: one sheet mixes cells of 4 to 9 px (2026-12-26-interface-sheet-grids-measured.md) |
| 16 | The maps of `normals --materials` in a game engine | done in Unity, 2026-12-26: maps right, the advice on light styles was wrong (1.54.4) |
| 17 | The eval case `trigger-3d` was never run | done, 2026-12-25: 3 of 3 (T-20261225-1 in TESTS.md) |
| 18 | `snap` shrinks a single plain sprite whose steps fit a grid | shipped 1.54.4, 2026-12-26 (2026-12-26-single-sprites-measured.md) |

## 1. `snap` halves finished sprites (a fault, not an idea)
Seen 2026-12-25 on 12 finished sprites of 41 to 59 px: `pxw.py snap` with its defaults returns 10 of them at about half
size (50 x 50 becomes 21 x 25; a quarter to two thirds of the pixels change). When no grid is found, the run-length
fallback of 0.41.0 takes the commonest run of one colour, 2 px, for the pitch. `--pitch-fallback off` keeps all 12, and
`make` keeps them too.
- Start: `snap_with_fallback`, `runlen_pitch`. Does a cell of the proposed grid really hold one colour? In these sprites
  17 to 55% of the 2 x 2 blocks do, at the best phase.
- Keep: the renders that the fallback was built for (CHANGELOG 0.41.0 and its tests).
- Done when: finished sprites come back unchanged by default, and those tests still pass. This changes output, so the
  CHANGELOG says why. Add drawn native sprites with 2 px runs to the tests.

## 2. Plain drawings after a smooth enlargement
Exact size on 900 drawn sprites with 1.48.1: 73% at 32 px, 60% at 48 px, 49% at 64 px.
- Start: ai-docs/notes/2026-12-25-snap-bench.py. Sort the misses by the step that lost them: not among the six candidates,
  beaten on strength, over the contrast limit, not flat, a multiple, or off by one cell.
- Baseline: 1.48.1. Done when: a clear gain with no new misreads on native sprites, pictures or the 43 kinds of damage. A
  size that cannot be told apart from its neighbour by the picture is a finding, not a miss.

## 3. Warped and drifting grids
On the benchmark: warp 36%, warped blur 0%, blocks of uneven size 18%; Pixel Art Fixer reaches 93 to 100%.
- Start: ai-docs/notes/2026-12-24-grid-finders-measured.md, what was tried and dropped. Untried: a pitch and offset per
  window, joined into one smooth line for each cell edge, starting from the even grid.
- Baseline: 1.48.1, and Pixel Art Fixer (MIT) for the numbers only. Write it fresh.
- Drop when: it costs more than a point on even grids or finds grids in pictures that have none.

## 4. Leftovers
- `tilecheck` calls a seam on an almost flat tile that wraps.
- `halo` misses an even rim two pixels wide.
- `tilevary --mask` was never run with a real edit model. Use a local one through comfyui-gen.
- ai-docs/notes/2026-10-24-wiki-verify.py ran for over four minutes without output on 1.45.0 and 1.48.0. Find the step that
  hangs and give it a time limit.

## 5. UI kit cutter
One JSON template of named rectangles cuts every sheet of the same layout: panels, buttons with their states, bars, icons. A
new sheet is then a new skin.
- Have: `nineslice` checks one panel; `items` finds loose shapes; `atlas` packs.
- Build: cut by template; check that nothing crosses a rectangle's edge, that no named part is empty and that all states of
  a button have one size; margins per part from `nineslice`; one JSON for the engine. Perhaps a first template proposed from
  a sheet.
- Baseline: `items` on the same sheet. Show it on two generated sheets with one layout.

## 6. Hex tiles
- Have: `tile`, `tilecheck`, `tilevary`, `tilelay` and `iso`, all for square cells.
- Build: an exact pixel mask, pointy and flat topped, that covers the plane with no gap and no overlap; cut a texture to
  it; the seam check on all three pairs of sides; a laid preview.
- Test first: the mask laid over a field covers every pixel once. Baseline: the mask of a polygon drawn with Pillow.

## 7. Colours and mood from a reference picture
- Have: `palette --palette from:ref.png` (nearest colour), `swap --ramp` (by lightness), `fog`, palette shift.
- Question: does a mapping that carries over the lightness and hue relations beat `swap --ramp` and nearest colour? Measure
  whether the order of lightness survives, how many colours merge, and look at the pictures.
- Drop when: people would pick the baseline. Matching that keeps light steps already failed: it turned hair crimson
  (2026-12-25-colour-reducers-measured.md).

## 8. Material maps
Depth, and one packed picture with red for glow, green for roughness, blue for reflectivity.
- Have: `normals`, the `relight` effect.
- Build: a material per palette colour, given as JSON, written as flat maps; glow is the useful one. Depth only if it beats
  the shape that `normals` works from. No guessing of materials without saying so.
- Show: one sprite lit with and without the maps. Check the channel order against the documents of the engines named.

## 9. Clean-edge rotation
RESEARCH.md lists cleanEdge as not adopted in 0.23.0; it was never measured. Compare on our sprites at 15, 30 and 45
degrees: line width, orphan pixels, lost details, and the way back to the start. Read its licence; write it fresh or drop it.

## 10. Ramps ordered by touching colours
Order a palette into ramps by which colours touch in a sprite, not by lightness and hue alone. Use: better groups for
`swap --step`, `ramp --check` and palette pictures. Baseline: the ramps `swap --step` finds today, on sprites whose ramps are
known.

## 11. Figures that face the centre
Some 3 x 3 sheets show each figure looking at the middle, so the top left one faces down right. `dirs --names` may cover it.
Test on a drawn sheet; if so, one line in the reference is the whole job.

## 12. For other plugins
Search each plugin first; one pull request per repository, by its own rules.
- comfyui-gen: an edit mask without transparency can select the whole picture, so check masks before a run; job files that
  can be run again without doing the work twice; the prompt and guidance rules of RD Flow 64, tested on a local model.
- polywright, cinewright: recording a browser scene on a stepped clock, one frame at a time, so that every take is identical.

Items 13 to 17 are the open findings of items 1 to 12, added 2026-12-25 on the owner's request; 18 was found with item 13.

## 13. Sheets of native sprites
17 of 144 sheets of native sprites come back smaller, through the first two detectors (2026-12-25-bent-grids-measured.md).
- Start: 2026-12-25-sheet-bench.py. Baseline: 1.54.0.
- Done when: clearly fewer sheets are misread, and no enlargement is lost, neither of the same sheets nor among the 43 kinds of
  damage.

## 14. `load_palette` on a wrong file
A line with a word of six or eight letters, as in a JSON object, reaches `parse_rgb` and ends in a traceback. Every command
prints one JSON object, so this has to be a JSON error that names the line. Files that load today keep their colours.

## 15. Generated interface sheets
`snap` without `--scale` returns them as they are; `uikit` works with a template. Measure first why: no rhythm, several pixel
sizes in one sheet, or a limit that is too strict. Several sizes in one sheet cannot have one right answer: then rule it out.

## 16. Material maps in an engine
Load the maps in one engine that is installed here and light the sprite: channel order, glow and normal direction as the
documents say. A fault becomes a fix; otherwise a line in the note is the whole job.

## 17. `trigger-3d`
Run the case of evals/evals.json by the rules of TESTS.md and record the result.

## 18. A single plain sprite
A shape without an outline has no detail one pixel wide, and its few steps fit some grid: one frame of a waving flag, 48 px,
comes back as 13 x 12, a faceted stone of 43 px at 9.6 px a cell. On a sheet the other copies settle it (item 13); alone
nothing does yet.
- Start: `one_px_detail` gives 0 lines and 0.6 to 0.8 corners here. `plain` in 2026-12-25-sheet-bench.py draws such shapes.
- Idea, untried: a picture with clean transparency and few colours was never resampled unevenly, so all its edges have to lie on
  the lines of the grid. A render reduced to a palette is the case that must not be lost.
- Drop when: it costs renders or damaged enlargements. A warped copy and a waving flag can be the same picture.
