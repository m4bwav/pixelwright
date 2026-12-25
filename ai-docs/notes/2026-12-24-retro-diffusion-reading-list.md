# Retro Diffusion: reading list for pixelwright

Worked by ai-docs/plans/2026-12-24-retro-diffusion-blogs-continue-prompt.md. Blog index and sitemap read 2026-12-24: eight
posts. "Gaps only" means the post was read once for missing features; its numbers and methods were not compared.

## Blog posts (https://retrodiffusion.ai/blog/...), in reading order
| Post | State | What to look for |
|---|---|---|
| `rd-flow-64-technical-report` | **unread** | how they keep exact palettes and real transparency at 64 px, how they judge results, what the training data had to pass |
| `ai-pixel-art-isnt-pixel-art` | gaps only, 2026-12-24 | their tests for false pixel art, against `snap`, `blocks`, `offgrid` and `tells` |
| `pixel-art-benchmark` | gaps only, 2026-12-24 | what is measured and how, against our gates |
| `pixel-art-color-palettes` | gaps only, 2026-12-24 | reduction and matching steps, against `palette`, `ramp` and `fit` |
| `pixel-art-at-scale` | gaps only, 2026-12-24; gave `items` (1.45.0) | the checks per cell and the retry rule |
| `how-burrows-art-is-made` | gaps only, 2026-12-24; gave the tile family (1.43.0) | terrain and animation checks, what they rejected and why |
| `game-ui-from-one-image` | gaps only, 2026-12-24; gap 7 waits | crops, 3-slice and 9-slice, against `nineslice` |
| `design-studio-pixel-art-workflows` | gaps only, 2026-12-24 | the eleven asset kinds, against our recipes |

## Public pages, after the posts
Allowed by robots.txt. Read what each says it does and its options; compare on our own images.

| Page | State | Compare with |
|---|---|---|
| `/tools/pixel-art-fixer`, `/tools/image-to-pixel-art`, `/tools/k-centroid-downscale` | unread | `snap`, `pixelize` |
| `/tools/color-reducer`, `/tools/palette-converter`, `/tools/palette-extractor`, `/tools/palette-ramp-maker` | unread | `palette`, `swap`, `ramp` |
| `/tools/pixel-art-outline`, `/tools/pixel-art-rotate` | unread | `clean`, `rotate` |
| `/tools/sprite-sheet-slicer`, `/tools/sprite-sheet-maker`, `/tools/sprite-sheet-to-gif` | unread | `items`, `anim`, `pack`, `atlas` |
| `/ai-tileset-generator`, `/ai-sprite-sheet-generator`, `/ai-pixel-art-animation-generator`, `/rd-flow` | unread | `tilecheck`, `dirs`, `anim` |
| `/app/guide`, `/app/guide/api` | unread | the recipes |

Not for pixelwright: the 3D generator pages (polywright), pricing, comparisons and account pages.
