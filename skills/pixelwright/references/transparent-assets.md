# Transparent assets without ghost faces

Image models paint a background. If you cut it out by colour, anything in the subject near that colour (grey-green
skin, grey hair, eye whites on a light ground) gets cut too. That leaves see-through "ghost" holes in faces. Pick
the route by what the model can do, best first.

## 1. Render on transparency (preferred)

| Route | How | Notes |
|---|---|---|
| gpt-image-2 / gpt-image-1 API | `background: "transparent"`, `output_format: "png"` | Real alpha, in API preview for gpt-image-2 (2026). Check that the PNG has an alpha channel and no painted checkerboard. Edits may drop the alpha: cut last. |
| LayerDiffuse (ComfyUI-layerdiffuse) | SD1.5 / SDXL checkpoints, "Generate FG" + decode RGBA | Native alpha from the latent. Works with SDXL pixel-art LoRAs. Z-Image and Flux need a community port, so test it before trusting it. |
| Leonardo, Recraft, Ideogram | "transparent background" toggle | Hosted. Check the licence before shipping. |

Prompting "transparent background" on a model without alpha output gives you a painted checkerboard, not
transparency. An img.ly test found 13 of 15 models scored zero on real alpha.

## 2. Render on a key the subject cannot use, then key it

Ask for a flat key colour that the subject does not use: magenta (#FF00FF) for green zombies, green for pink or red
subjects. Never use grey or lavender behind grey or green skin. Then run `pxw.py bg IN OUT --key auto`. It refuses,
and names the better key, when the subject comes too close to the background.

## 3. Cut a light or grey background safely (fallback)

`pxw.py bg IN OUT --fringe 2 --holes 20 --tol 18 --shadow`
- `--tol 18`: stops the border flood from leaking into pale skin that has no dark outline. At 40 it ate the scalps
  of the Pixel Horde zombies.
- `--holes N` now clears an enclosed patch only when it really is the flat background (mean distance within
  tol/4). Before 1.23.0 it cleared any patch within tol, which caused the ghost faces.
- `--shadow` clears the cast shadow (the background's hue, darker), which a tight tol would keep.
- Matting models (BiRefNet, RMBG in ComfyUI) work for photos and soft edges. They also clear enclosed
  background-coloured areas, so run `holes` after them too.

## Detect and fix

`pxw.py holes SPRITE --source UNCUT [--fill OUT]`, where UNCUT is the render before the cut, at the same size.
- Each enclosed see-through patch is a `gap` (the source showed flat background there) or a `bite` (it was subject).
  `leaked_px` counts subject pixels cut from outside (open bites), not counting the cast shadow. The command exits 1
  on any bite, or when `leaked_px` is over `--leak` (12).
- Without `--source`, a patch whose ring is less than half dark outline is a `suspect`.
- `--fill OUT` restores bites from the source, or from the nearest colour when there is no source. Open bites
  need a re-cut with the settings above, not a fill.

Gate every cut sprite with `holes` before it goes into a sheet. Check the result on a saturated colour (magenta,
dark green), not on a background close to the original one.
