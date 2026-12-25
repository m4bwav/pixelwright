# Retro Diffusion public posts: gaps for pixelwright (2026-12-24)

Read: seven blog posts under https://retrodiffusion.ai/blog (all but the RD Flow 64 report) and the MIT-licensed README
and skill of https://github.com/Retro-Diffusion/retro-diffusion-mcp. Vendor claims; nothing here was run. Product ideas
only: write everything fresh. The site's robots.txt disallows `/store`, `/app/` and `/app/guide/aseprite` for AI agents.

Each idea was searched for in `pxw.py`, the skills and RESEARCH.md. Earlier harvests: `2026-12-03-retro-craft-email-harvest.md`
(cubenet, ladder) and `2026-12-24-retro-diffusion-studio-v2.md` (layers).

## Outcome (2026-12-24)
- 1 and 2 shipped in 1.43.0: `tilecheck`, `tilevary`, `tilelay` (2026-12-24-tile-families-measured.md).
- 3: the layered model is ruled out as a mask source; SAM 3.1 with a rough box works, as comfyui-gen's `sprite_mask.py`.
- 4 shipped in 1.44.0: `motion`, `halo` (3 and 4: 2026-12-24-part-masks-and-views.md).
- 5 shipped in 1.45.0: `items` (2026-12-24-item-sheets-measured.md).
- 6 and 7 wait for a project that needs them.

## Gaps, best first
1. **Terrain tile families.** One tile repeated shows its grid, however clean the seam. Their case study keeps a 2 px ring
   of the base tile fixed, repaints only the inside for plain variants, makes rare feature variants more loosely, then lays
   the ground in ragged patches, each with its own variant and offset. We have `tile` (one tile, `seam_ratio`) only.
   Build: a ring mask for an edit model or a code-made variant; a gate for a set (ring identical, mean colour drift, colours
   outside the family, seam of every pair); a patch layout preview beside the naive repeat, plus the layout as data.
2. **More tile faults.** A border ring lighter or darker than the inside, a baked light gradient, lone-pixel share, and one
   bold feature that will repeat as an icon. `tile` reports the seam only.
3. **Masks for `layers`.** Theirs finds the parts itself; ours needs a mask or a box. comfyui-gen already runs a layered
   image model, so try its output as the masks before adding any model. Measure on real sprites: does the cut follow the art?
4. **Checking views.** A motion heatmap over a strip (which pixels change, how often) and a cut-out shown on black, white and
   magenta to expose halos. `bg` counts fringe pixels and `contact` lays frames out; neither view exists.
5. **Several small sprites per generation.** Sixteen 64 px cells on one 256 px canvas, grouped by colour, then cut and
   checked per cell. The gutter finder inside `anim` and `dirs` could serve a plain item-sheet cutter.
6. **Material maps for relighting.** Depth, emissive and roughness beside the normal map. `normals` and the `relight` effect
   cover the common case; do this only when a game needs it.
7. **UI kit cutter.** One template of rectangles cuts every sheet of the same layout, so a new sheet is a new skin.
   `nineslice` checks one panel at a time.

## Already covered
Grid repair, palette conversion and ramps, clean rotate, seam check, outline, sheet to atlas, partial alpha and stray-pixel
gates, padding before an edit model, palette cycling, loop and foot-line gates, hit-spotting frames for sound.

## Not pixelwright's
Image, animation and 3D generation (comfyui-gen, polywright), audio (sfxwright, musicwright), hosted studio and billing.
