# pixelwright handoff

2026-12-26: the queue ai-docs/notes/2026-12-25-remaining-ideas-queue.md is closed, items 1 to 18. Last releases: 1.54.2 (sheets of frames keep their size), 1.54.3 (wrong palette files are named), 1.54.4 (single plain sprites keep their size; the right light style for glow in Unity). Wiki and installed plugin are at 1.54.4. Nothing waits on the owner, and no next item is chosen.

Known and left as they are: `snap` still shrinks about one of nine flags that wave by only a pixel or two (2026-12-26-single-sprites-measured.md); the material maps were not tried in Godot, which is not installed here; interface sheets need `--scale`.

A new idea goes into the queue as a new row; then `Execute ai-docs/plans/2026-12-25-remaining-ideas-continue-prompt.md`. Before any change to `snap` read L-115, L-116 and ai-docs/log/2026-12-25-snap-sheets-1542.md: how to rebuild the picture sets, and which benchmarks to run after every edit.

2026-12-25: 1.49.0 adds `rendersheet` (3D model to a pixel art sheet in N facings, with polywright 1.4.0). Log: ai-docs/log/2026-12-25-rendersheet-1490.md.

The blog list is read; its prompt (2026-12-24-retro-diffusion-blogs-continue-prompt.md) is only for a new post, email or link.

2026-12-25: 1.46.0 to 1.48.1. `snap` has a second grid detector (27% to 85% exact on 1,204 damaged upscales) and takes the middle of a cell; `bg` clears a painted transparency checkerboard; `palette --reduce cluster`. Open: warped grids. The wiki shows both rescues; its check program is ai-docs/notes/2026-12-25-wiki-verify-snap-board.py. Log: ai-docs/log/2026-12-25-retro-diffusion-list-done.md.

2026-12-24, evening: gaps 1 to 5 from the public posts are closed. 1.43.0 `tilecheck`, `tilevary`, `tilelay`; 1.44.0 `halo`, `motion`; 1.45.0 `items`. Masks for `layers` come from a rough box and SAM 3.1 (`sprite_mask.py` in comfyui-gen); the layered image model is ruled out. The wiki has recipes for all of them and the command list of 1.45.0. Open: `tilevary --mask` was never run with a real edit model; `tilecheck` calls a seam on an almost flat tile that wraps; gaps 6 and 7 wait for a project that needs them.

2026-12-24: 1.42.0 adds `layers` and `aseprite --layer`. Open idea, not started: let a segmentation model draw the part masks for `layers`. Log: ai-docs/log/2026-12-24-layers-1420.md.

2026-12-24: the README and a new wiki page cover Aseprite; its check program is ai-docs/notes/2026-12-24-wiki-verify-aseprite.py. The exports also pass in the real Aseprite 1.3.18.7 (ai-docs/notes/2026-12-24-aseprite-app-check.py). Untested: an Aseprite MCP server. Log: ai-docs/log/2026-12-24-aseprite-docs.md.

2026-12-18 later: `neonrain` is in the wiki Effects Catalog (section 46), Gallery, Recipes and README. Log: ai-docs/log/2026-12-18-gallery-neonrain.md. The wallpaper harvest has no open lines; next work only if Mark points at a new piece.

2026-12-18: 1.39.0 `neonrain` (multicolour rain into mirrored colour pools, adopt-partly) and `find` reads videos. 6 pixel-art videos added to the private folder. Open: neonrain pool denser under objects plus sideways glow smear; wider rain palette. Nothing waits on Mark. Log: ai-docs/log/2026-12-18-video-miss-neonrain.md.

## Gallery (2026-12-17)

PR #169: every 1.37/1.38 effect is in the wiki Effects Catalog (sections 32 to 45, 20 fps loops), the Gallery, a new
Recipes section and three README rows; all catalog GIFs are now at least 512 px. Log: `log/2026-12-17-gallery-motion-loops.md`.
Nothing left.

## Pixel-art technique harvest (2026-12-17)

1.38.0 (PR #168) closed every open line for the wallpaper source: eleven new effects (foam, bolt, dissolve, wipe,
relight, mirror, billow, stipple, bokeh, sway; glint scan) plus `snow --wobble` and `glitch --split`. Log:
`log/2026-12-17-motion-effects-2.md`. Left: bolt, dissolve, relight, bokeh, wobble and split were not measured
against a real piece (no clean piece found); measure them when one turns up. The source is closed unless Mark
points at another piece.

Earlier:

1.35.0 and 1.36.0 measured stills only and missed what moves. After Mark pointed at a spinning moon and lava-lamp
crystals, 1.37.0 added `spin`, `flow` and `tech --sheets` (PR #166). A read of every animated piece found 10 effects
pixelwright lacks; they are `left:` lines in harvest-local/candidates/local-pixelart-motion.md. Next:
`Execute ../photowright/ai-docs/plans/2026-12-17-pixelart-techniques-continue-prompt.md`

## Current work: wiki Effects Catalog

20 effects live on the wiki page Effects-Catalog (wiki commit `fd5eff7`), built by `.github/make_effects.py`
(PR #124 for 1 to 10, PR #128 for 11 to 20). Round two log: `log/2026-12-05-wiki-effects-catalog-2.md`.

## Next single action

Optional next round (21 to 30): `Execute ai-docs/plans/effects-catalog-continue-prompt.md`. Untried candidates:
buildup/assemble/collapse (brief/plan formats need reading first), squash, dirs, tileset, make, plus other
commands in `pxw.py --help`.

## Owed code

None. No pxw bugs found while building the catalog.

## Older records

0.8.4 flicker follow-up: [wiki note](notes/2026-10-24-github-wiki.md), [PR #17](https://github.com/m4bwav/pixelwright/pull/17).
