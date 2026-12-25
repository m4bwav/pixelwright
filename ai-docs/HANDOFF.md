# pixelwright handoff

2026-12-25: the queue ai-docs/notes/2026-12-25-remaining-ideas-queue.md is empty; its table says what shipped (1.48.2 to 1.54.0) and what was ruled out (mood from a picture, clean-edge rotation), each with a note. The wiki describes 1.54.0. No next item is chosen.

Open findings, not started:
- `snap` takes 17 of 144 sheets of native sprites for enlarged ones, through its first two detectors (since 1.49.1).
- `snap` without `--scale` finds no grid on generated interface sheets; `uikit` works with a template.
- The maps of `normals --materials` were not tried in an engine.
- `load_palette` ends in a traceback, not in a JSON error, on a file with a six-letter word such as a JSON object.

2026-12-25: 1.49.0 adds `rendersheet` (3D model to a pixel art sheet in N facings, with polywright 1.4.0). Open: the eval case `trigger-3d` (evals/evals.json) was added but never run. Log: ai-docs/log/2026-12-25-rendersheet-1490.md.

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
