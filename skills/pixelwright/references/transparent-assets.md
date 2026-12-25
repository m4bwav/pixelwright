# Transparent assets without ghost faces

Image models paint a background. If you cut it out by colour, anything in the subject near that colour (grey-green
skin, grey hair, eye whites on a light ground) gets cut too. That leaves see-through "ghost" holes in faces. Pick
the route by what the model can do, best first.

## 1. Render on transparency (preferred)

| Route | How | Notes |
|---|---|---|
| gpt-image-2 / gpt-image-1 API | `background: "transparent"`, `output_format: "png"` | Real alpha, in API preview for gpt-image-2 (2026). Check that the PNG has an alpha channel and no painted checkerboard. Edits may drop the alpha: cut last. |
| LayerDiffuse (ComfyUI-layerdiffuse) | SD1.5 / SDXL checkpoints, "Generate FG" + decode RGBA | Native alpha from the latent. Works with SDXL pixel-art LoRAs. Z-Image and Flux need a community port, so test it before trusting it. |
| Gemini Nano Banana 3 API (`gemini-nano-banana-3`, `v1beta`) | `background: "transparent"`, PNG only | Real alpha; the older Gemini image models have none. Describe the subject only: naming a checkerboard or a white, black or solid background paints squares or leaves fringes. Hosted and paid. |
| Leonardo, Recraft, Ideogram | "transparent background" toggle | Hosted. Check the licence before shipping. |

Prompting "transparent background" on a model without alpha output gives you a painted checkerboard, not
transparency. An img.ly test found 13 of 15 models scored zero on real alpha.

Already have such a picture? `pxw.py bg IN OUT` sees the board by itself (`checkerboard` in the summary) and clears both
greys. Run it on the full-size render, before `snap`, since a thin outline can open there and let a white body leak out.
`--holes 300` also clears gaps inside the subject, but takes white parts with it. Rendering on a key colour is still
cleaner: a white or grey part that touches the board without an outline goes too.

Two checks on any PNG that comes with alpha: read the alpha range, not the mode (an RGBA file can be 255 all
over), and expect alpha 1 to 5 in areas that look empty. Those widen a crop, so use `pxw.py crop IN OUT --floor 16`.

## 2. Render on a key the subject cannot use, then key it

Ask for a flat key colour that the subject does not use: magenta (#FF00FF) for green zombies, green for pink or red
subjects. Never use grey or lavender behind grey or green skin. Then run `pxw.py bg IN OUT --key auto`. It refuses,
and names the better key, when the subject comes too close to the background. It also refuses a render on flat
white: cut that with `pxw.py bg IN OUT --colour fefefe --tol 12` (L-107).

## 3. Cut a light or grey background safely (fallback)

`pxw.py bg IN OUT --fringe 2 --holes 20 --tol 18 --shadow`
- `--tol 18`: stops the border flood from leaking into pale skin that has no dark outline. At 40 it ate the scalps
  of the Pixel Horde zombies.
- `--holes N` now clears an enclosed patch only when it really is the flat background (mean distance within
  tol/4). Before 1.23.0 it cleared any patch within tol, which caused the ghost faces.
- `--shadow` clears the cast shadow (the background's hue, darker), which a tight tol would keep. Since 1.24.0
  it grows only through channels 3 px wide: before that it also took dark clothes of the background hue (navy
  jeans, black armour on lavender) through 1-2 px outline gaps. Only the bottom band at the feet counts as
  shadow, since dark clothes can also open to the background through a wide gap (L-099).
- Matting models (BiRefNet, RMBG in ComfyUI) work for photos and soft edges. They also clear enclosed
  background-coloured areas, so run `holes` after them too. ComfyUI's native `RemoveBackground` node loads
  BiRefNet v1 (`birefnet.safetensors`, MIT) and, since 0.48, BiRefNet v2 (`birefnet_v2_dis5k_bf16`, DINOv3-L
  backbone). Measured 2026-12-17 (L-109 `birefnet-v2-keeps-strands`): v2 keeps hair and fur strands v1
  drops, and on a sprite with known alpha its edge error was 4x lower (0.010 vs 0.045 on a flat key; 0.010 vs
  0.039 on a painted backdrop, where `bg` fails outright). The v2 weights are under Meta's DINOv3 License
  (commercial use allowed, weapons and military uses barred, "Built with DINOv3" if redistributed): use v1 by
  default until the owner accepts that licence. Neither model makes glass see-through: it comes out opaque
  with the background baked in.

## Detect and fix

Always run the gate with `--fill`: `pxw.py holes CUT --source UNCUT --fill FINAL`. It restores bites and, since
1.24.0, subject pixels that leaked out inside the figure's outline; `leak_left` must be 0.

### Anatomy of generated figures (vision step)
Image models add limbs: the pizza man rendered with a box in one hand also got two hands hanging free. No script
counts hands reliably (skin-blob counting was off by up to 5 on 33 stills). After every batch, lay the cuts out on
one labelled white sheet and check each figure against this list: one head, two arms, two hands, two legs, no
limb from nowhere, no hand merged into a prop. Rerender a failure with a prompt that leaves no free hand to invent
("both arms hanging at his sides, hands empty", or the prop worn: "pizza bag strapped on his back").

### Rigged frames
`pxw.py intact STILL FRAMES...` checks every frame made from one figure: no more pieces than the still (a fist or
foot that came loose) and no hue that grows by over 25 % and 2 % of the figure (a doubled arm). Frames that recolour
on purpose (shut eyes) grow a hue legitimately: check them separately. A rig that cuts limbs should measure the limb
line from the figure (the hand, the legs' own span), never from fractions of the figure box: props and backpacks
widen the box and move the cut off the limb.

Two more faults `intact` was blind to by default, both seen in play:
- **Ghost of a moved limb.** A rig that slides an arm strip and refills the vacated pixels from the original still
  leaves the arm's old outline standing beside the moved arm, so the figure looks doubled. Fill vacated pixels from
  the torso column next to the cut (transparent where that column is empty), never from the original. Gate arm and
  upper-body frames with `intact ... --ghost 0.15` (counts dark outline pixels inside the figure against the still).
  Do not use `--ghost` on walks: crossing legs add real inner outline.
- A hand that pulses (grows and shrinks each step) means the limb cut runs through it: half moves, half stays.
  `intact` cannot see it (same hue mass, same pieces). Check `pxw.py rigid <still> <frames> --box <hand box>`, and
  cut the arm on a line measured from the hand's back edge, with the strip running to the hand's lowest row (L-100).
- Clothing that swings with an attacking arm (a coat panel, a shirt edge, a jacket hem) means the rig cut a rectangle,
  not the limb. Cut a sleeve-wide band from the hand up to the shoulder, leave the rest on the body, fill the torso
  behind it, and gate the piece with `pxw.py limbcut <still> <mask> --hand <hand box>` (L-101). The band is about
  1.35 times the hand's width and turns at its top. Find the hand by a skin vote filtered on chroma (a white hat or
  a blue gown wins a plain one), measured on the blob's bottom rows, where a bare forearm does not widen it. An arm
  bent round a prop swings the forearm only.
- **Backdrop left at the feet.** `holes` and `intact` do not look at the gap between the legs (enclosed, so the
  border flood never reaches it), at haze, drips and shadow under the shoes, or at 1 to 4 px see-through specks.
  A walk tears the leg gap into a strip and swings the floor bits like shards. Run `pxw.py debris <cut> --bg-from
  <uncut> --fix` on every still before the rig and on the built frames (`--lying` for death and trip frames), then
  look at the feet at 4x. Cleaning moves the figure box, so keep hand boxes and arm lines in still pixels, never as
  fractions of it. Where a prop covers both shins, sway the lower body as one piece (L-102).
- **Loose pixels.** Specks the still carried, and crumbs from a rotation or shear, flicker in play even when
  `intact` passes. Gate every built frame with `pxw.py islands <frames> --fix` (L-099).
- **A lying figure rests on its body, not on a limb.** Its bottom row sits on the floor, so a limb hanging below
  the body lifts the body into the air. Turn the limb to point along the body. The lowest tenth of the rows should
  hold the widest run of the figure; no gate checks that yet, so look (L-108).
- **Split skirt.** A floor-length gown, robe or apron has no gap between the legs. A leg rig splits the cloth in two
  and swings the halves apart (darkening the far one), which reads as a torn dress. Keep the lower body one piece
  (a small pendulum sway for the walk; whole-figure rotations for falls and trips) and judge which figures have
  one by eye: a gap test on the split column is fooled by trains and hems. Knee-length coats can still split below
  the hem.

`pxw.py holes SPRITE --source UNCUT [--fill OUT]`, where UNCUT is the render before the cut, at the same size.
- Each enclosed see-through patch is a `gap` (the source showed flat background there) or a `bite` (it was subject).
  `leaked_px` counts subject pixels cut from outside (open bites), not counting the cast shadow. The command exits 1
  on any bite, or when `leaked_px` is over `--leak` (12).
- Without `--source`, a patch whose ring is less than half dark outline is a `suspect`.
- `--fill OUT` restores bites from the source, or from the nearest colour when there is no source. Open bites
  need a re-cut with the settings above, not a fill.

Gate every cut sprite with `holes` before it goes into a sheet. Check the result on a saturated colour (magenta,
dark green), not on a background close to the original one.
