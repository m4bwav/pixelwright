# What went to the other plugins (2026-12-25)

Item 12 of 2026-12-25-remaining-ideas-queue.md.

## Masks (comfyui-gen)

The idea said a mask without transparency can select the whole picture. ComfyUI does the opposite: a picture without alpha gives an
empty 64 x 64 mask, so nothing is edited, without a word. `comfy_gen.py check` now fails on a mask that covers nothing or everything.

## Jobs that can run again (comfyui-gen)

`comfy_gen.py vary --ledger FILE`. The same line run three times against a server queued 2 jobs, then 1 new one, then none.

## Captions and guidance of RD Flow 64

- Guidance 3 to 4 is a finding about that model. The local model is distilled and runs at 1.
- Captions of 112 to 134 words against a few words, FLUX.3 Klein, six subjects, two seeds. Set beforehand: a lower `off_axis_share` in
  `offgrid` for 9 of 12 pairs, and better sprites. Result: 4 of 12, and the knight turned into a smooth illustration. Ruled out.
- What they do give: the same design with another seed, and the whole figure in the picture.

| Subject | Short, two seeds | Long, two seeds |
|---|---|---|
| knight | 0.088, 0.133 | 0.178, 0.193 |
| chest | 0.054, 0.121 | 0.189, 0.071 |
| potion | 0.058, 0.077 | 0.065, 0.120 |
| slime | 0.067, 0.086 | 0.051, 0.048 |
| tree | 0.115, 0.185 | 0.134, 0.161 |
| cat | 0.063, 0.092 | 0.078, 0.121 |

## A stepped clock for browser scenes

polywright and cinewright record no browser pages, so nothing was added there. threewright does, with `tw video`, and its takes were not
the same: with CSS animations and `setInterval` on the page 0 of 30 frames matched. From threewright 1.48.0 all 30 do. 1.48.0 let
the timers of a page without a canvas start early; both takes were wrong in the same way, so comparing takes did not show it. The picture
of the wiki example did. Use 1.48.1.
