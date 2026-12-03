<!-- harvestwright: patchgg-pixelfx https://github.com/patch-gg/pixelfx tier - 2026-12-02 -->
<!-- harvestwright: asf-ground-speed https://github.com/0x0funky/agent-sprite-forge/blob/main/skills/video2dsprite/scripts/pixel_motion.py tier - 2026-12-02 (MIT, idea only) -->
<!-- harvestwright: asf-gait-period https://github.com/0x0funky/agent-sprite-forge/blob/main/skills/video2dsprite/scripts/gait_loop.py tier - 2026-12-02 (MIT, idea only) -->
<!-- harvestwright: asf-temporal-hysteresis https://github.com/0x0funky/agent-sprite-forge/blob/main/skills/video2dsprite/scripts/finish_frames.py tier - 2026-12-02 (MIT, idea only) -->
# Effects from a model's animation (ChatGPT GIF, video frames)

Explosions, lightning, fire and spells are hard in code and easy for a model. Image models draw soft "HD pixel
art": no shared grid, 250+ colours, a background tint, a blast that wobbles ([L-090](../../../LEARNINGS.md)). Ask for the fixes in the
prompt, then clean in one pass:

- Prompt: "flat solid pure magenta #FF00FF background in every frame" (green #00FF00 for violet or purple
  effects, or the key eats them); pin it: "the bottom edge is the ground line and the explosion hits it at the
  bottom centre, at the same point in every frame"; "fine pixel art, each art pixel 2 to 3 image pixels wide";
  "the tallest flames reach about 85 percent of the frame height, empty background above and at both sides".
  Re-roll coarse or cut-off takes (about 5 in 7 usable). Any reachable video model can stand in for ChatGPT:
  same prompt rules, frames via ffmpeg.

```
pxw.py anim <fx.gif | frames...> <outdir> --name fx [--key magenta|green] [--scale 2.6] [--colours 20]
    [--neutral-greys] [--palette game.hex] [--anchor bottom|none] [--only 3-14] [--sheet 4x4]
```

One grid for every frame (detected over all frames pooled; soft art has none, so the command stops and asks for
`--scale`: measure one art pixel on a zoomed frame), the key cleared and its spill removed, one palette for all
frames with up to 6 extra colours for small far-off accents (embers), key-tinted greys made neutral with
`--neutral-greys`, frames that touch the ground pinned to one x, then frames, `<name>_sheet.png` + `.json`
(rects, durations), a `.hex` palette and a contact sheet. `--extrude N` pads every sheet frame with N copies of its
edge pixels (no bleeding under filtering; the JSON rects point inside the padding); `--tag
name:from-to[:forward|reverse|pingpong|pingpong_reverse[:repeat]]` (repeatable) writes Aseprite-style
`meta.frameTags`, which Phaser, Godot and Unity importers read; pingpong turns without repeating its end frames.
`--sort` orders the `.hex` (default luma). `--palette` maps several effects to one game palette so
they belong together. The JSON prints colours and wobble before and after. Hit feel (hit-stop, flash, shake) is
game-juice's job.

One sheet instead of a GIF: some image models draw a whole action as one grid. Prompt (after u/Practical_Low29's
r/aigamedev post 1wbmvnm): "Make a simplified 128px pixel art <action> sprite sheet of this character, flat solid
pure magenta #FF00FF background, arrange it 4x4, frames in order: <idle, guard, punch, ...>", then
`pxw.py anim sheet.png out --sheet 4x4 --scale <s>`. Cells are cut at the empty gutters between figures (columns per
row, since model rows often sit offset), falling back to an equal split for an axis with no gutter; `--sheet-cut
equal` forces it. The JSON's `sheet` says how each axis was cut. Snap and palette are still needed: a test sheet
from a model still had 5,600+ colours after the snap and no grid shared across cells, so pass `--scale`.

## Glow and smoke: two layers (`anim --light-layer`)

A plain `anim` keeps alpha only at 0 or 255, so a soft glow halo is dropped and translucent smoke turns opaque
(a 60-frame simulated torch: coverage 0.84 to 0.07). `--light-layer` splits each frame in two, after the
two-buffer method of patch-gg/pixelfx (MIT) and Hugo Duprez: a colour sheet in the palette whose soft alpha is an
ordered Bayer 4x4 dither (none under `--light-floor`, default 96), and `<name>_light.png`, the same grid and
palette with alpha cut to `--light-steps` levels (default 4), drawn with additive blending in the engine (the JSON's
`light.blend` says `add`). The light layer carries the accents, so no extra accent colours are added. Torch: colour
layer 20 colours, light layer coverage 0.8398 of the input's 0.8398; held-out explosion the same (20 colours,
0.1406 of 0.1406). Gate the sheet with `pxw.py fxcheck` (timing-and-gates.md).

## Character actions from a video model

Untested here: tricks from u/FutureTechPilot's r/aigamedev post "Tricks for AI video to 2D battle animations"
(reddit.com/r/aigamedev/comments/1x8m8ly, MiniMax H3 in ComfyUI), reworded. Whole-sprite motion drifts more than
an effect does, so treat each clip as a draft to clean with `pxw.py anim`.

```
pxw.py action-inputs stance.png out --name punch [--last end_pose.png] [--size h3-608|h3-768|WxH] [--fill 0.5]
    [--bg ff00ff] [--floor HEX | --shade 0.8]
```

Builds both frames from one sprite: `<name>_first.png` and `<name>_last.png` at the model's size (H3 presets, or
WxH rounded down to a multiple of 32), the sprite scaled by a whole number with nearest neighbour (largest pose
at `--fill` of the height), feet on one ground line at the canvas centre (the mean column of the bottom two
rows, so a raised weapon does not shift them), on a darker strip spanning the width. With no `--last` both files
are the stance, so the loop closes. `<name>_inputs.json` keeps the scale, ground line, strip and boxes plus a
prompt line to paste. Exit 1 when more than 2 % of a pose's pixels sit near the background or strip colour (the
key would eat them later in `pxw.py anim --key`): pick another `--bg`.

- Floor strip: paint a slightly darker strip under the feet in the start image and say the character stands on
  it; the camera stops drifting and cropping (`action-inputs` draws it).
- Stance as first and last frame (FL2VA): every clip starts and ends in the same idle pose, so the loop closes
  and clips chain. H3 forces the end frame and often overshoots, then snaps back in the last second: trim it.
- On the spot: no travel inside the clip; the game moves the sprite for leaps, dives and slides.
- Describe only the character's own body ("rocks back on its shell, eyes squeezed shut", not "gets hit") so no
  stray objects appear, in plain words (not "gathering power" or "huge").
- Describe what is there, never name what should not be, even negated; end with "nothing else in the frame; only
  the character moves".
- Short actions: H3 renders at least 4 s, so render the minimum and retime after to one fixed frame count for
  every action.
- The game draws the hit (flash, stars, numbers) on the strike frame; that is game-juice's job.

## Ten characters from one clip (`anim --slots`)

From an r/aigamedev post, "ten 2D characters from one i2v walk" (reddit.com/r/aigamedev/comments/1xsvbmr), tested
2026-11-17 on MiniMax H3: put up to 10 characters in fixed slots of one start image (2x5 at 1056x608, each about
250 px tall on a darker floor strip), one i2v clip "everyone walks in place, don't interact", then cut it apart:

```
pxw.py anim <clip.mp4|frames/> <outdir> --slots 5x2 --align-feet --find-loop [--slot-height 200] [--name walk]
```

- Each slot is keyed from its own border colour (a hue key when the border is saturated), so slots may sit on
  different colours.
- A slot whose character wears the key's colour is refused (`key_overlap` over `--max-overlap` 0.1, checked on five
  frames), and so is one whose raw foot row jumps more than `--max-jitter` (5 % of its height): re-render that
  character on a background colour no character uses. In the test the green frog on green was refused (overlap
  0.21) and the other nine passed (0.00-0.07).
- `--align-feet` pins every frame's lowest row and centre to the slot's median (foot jitter 0.9-2.2 px raw, under
  0.3 px after). `--find-loop` first measures the cycle period from the lag profile (`--period-min` 6 to
  `--period-max` 24 frames) and keeps a window of whole cycles where the wrap jump is least; with no period it
  falls back to the window of at least `--loop-min` 12 frames whose single wrap jump is smallest. `jump_over_step`
  under 1 means the seam is smoother than an ordinary step (0.22-0.57 in the test). The slot report's `loop`
  carries `T_subframe`, `harmonics` and `status`; `half-period-ambiguous` means a step (legs swapped) and a stride
  look alike, so the window spans two of them. Standalone: `pxw.py loop <frames/>`. On a synthetic walker
  (T 8-14, noise 8-20) the window was whole cycles in 32/32 clips against 26/32 for the wrap-jump search; legs
  that differ by 10 levels under noise 20 still fool it 5/16 times. Idea from 0x0funky/agent-sprite-forge (MIT).
- `--ground-speed` (with `--fps`, default 12) adds `gait` per slot: how fast the game must move a walk-in-place
  cycle so the planted foot does not slide. Standalone: `pxw.py gait <frames/|strip.png> [--fps 12]` prints
  `pxPerFrame`, `pxPerSecond`, `facing`, `footfalls`, `stepFrames`, `strideCells` and warnings (hop, pinned front
  edge). It reads the front edge of what touches the ground band, splits it at footfalls and fits a slope to each
  stance run; drawings held on twos are counted once, and a staff (a ground run at most `--pole-width` 2 px that
  rises straight) is left out. On a synthetic walk (0.5-3 px/frame, 0-2 % specks) the error was at most 0.143
  px/frame, where the body-centroid drift read 0.00-0.01. Idea from 0x0funky/agent-sprite-forge (MIT).
- Output per slot: `<name>_sNN/frames/`, a sheet and its JSON, plus `<name>_slots.json`; exit 1 when a slot was
  refused. A video input needs ffmpeg on PATH; a folder of frames does not.
- Cost: 6.3x less GPU time per character than one clip each; at 200 px the result is softer (0.72x the Laplacian
  sharpness of a solo clip), so render a character alone when it is shown larger than about 250 px.

## Flicker from noisy frames (`anim --hold`)

Video and i2v frames carry noise, so a pixel sitting between two palette shades flips shade from frame to frame
even where nothing moves. `--hold [margin]` (1e-3 when bare) keeps a pixel's previous palette colour while that
colour is within `margin` (squared OKLab distance) of its best match; a pixel whose alpha is inside `--alpha-band`
(0.35,0.65) keeps its previous opacity. Real changes still switch at once. A warm-up pass seeds frame 0 with the
last frame so a loop holds across its seam; `--hold-once` skips it for one-shots. The JSON gains `hold` with
`kept_pixels` per frame and `changes_plain` vs `changes_held`. On a noisy 8-frame test loop (sigma 3-10) still-pixel
flips fell 43-64 % with the same error and motion; not with `--light-layer`. Idea from 0x0funky/agent-sprite-forge
(MIT), written fresh.

## Pose from a mannequin render

Tested 2026-11-12 (R-20261113-1, 3 characters x 3 poses). To put a character in the pose of a grey mannequin
render (`pw.py`, or any posed figure), give an edit model the character picture and the pose picture.

- Default: Qwen-Image-Edit-2511 `qwen_image_edit_2511_fp8mixed` with the 2511 Lightning LoRA at 1.0, 4 steps,
  cfg 1, euler/simple, 1 MP. All Apache-2.0. About 39 s per image on a 16 GB card. Prompt: put the person from
  the first picture in the exact pose of the mannequin in the second, keep their face, clothes and background.
- It copied all three poses on all three people. Pose error (keypoint distance, lower is better) was 0.235.
- Fix when the style slips: add the AnyPose LoRAs (base 0.7, helper 0.7; Apache-2.0). Plain 2511 turned one
  photographic character into pixel art in 3 of 3 poses; AnyPose kept her a photo. Pose error is a tie (0.240),
  about 12% slower.
- Pitfall, background bleed: the output takes the mannequin's grey studio backdrop. AnyPose did it 2 of 9,
  plain 1 of 9, both on the same character. Render the mannequin on the character's own background, or check
  the border and reroll.
- Folded poses (sitting, hugging knees) gave no keypoints to score; judge those by eye.
