# Retro Diffusion: reading list for pixelwright

Worked by ai-docs/plans/2026-12-24-retro-diffusion-blogs-continue-prompt.md. robots.txt and the blog index were last read
2026-12-24: eight posts, all listed here. **Every line is read** (2026-12-24 and 25). The videos inside the articles were
not watched. A new post, email or link becomes a new line.

## Blog posts (https://retrodiffusion.ai/blog/...)
| Post | Read | What came of it |
|---|---|---|
| `rd-flow-64-technical-report` | 2026-12-24 | a comparison picture gave the painted checkerboard (1.47.0); the rest is model work, for comfyui-gen |
| `ai-pixel-art-isnt-pixel-art` | 2026-12-24 | led to their open grid finder and benchmark: second detector (1.46.0), block colour (1.46.1) |
| `pixel-art-benchmark` | 2026-12-24 | its open code scored our `snap` on 2,924 images (2026-12-24-grid-finders-measured.md) |
| `pixel-art-color-palettes` | 2026-12-24 | keeping light steps between touching colours: ruled out, it recolours hair and skin |
| `pixel-art-at-scale` | 2026-12-24 | `items` (1.45.0); nothing further |
| `how-burrows-art-is-made` | 2026-12-24 | tile family (1.43.0); nothing further |
| `game-ui-from-one-image` | 2026-12-24 | gap 7 waits for a project |
| `design-studio-pixel-art-workflows` | 2026-12-24 | gap 6 waits for a project |

## Public pages
| Page | Read | What came of it |
|---|---|---|
| `/tools/pixel-art-fixer`, `/tools/image-to-pixel-art`, `/tools/k-centroid-downscale` | 2026-12-24 | 1.46.0, 1.46.1; k-centroid as a cell's colour is worse than our median (14.9% against 11.0% wrong) |
| `/tools/color-reducer` | 2026-12-24 | `palette --reduce cluster` (1.48.0) |
| `/tools/palette-converter`, `/tools/palette-extractor`, `/tools/palette-ramp-maker` | 2026-12-24 | have it; ramps ordered by touching colours stay open |
| `/tools/pixel-art-outline`, `/tools/pixel-art-rotate` | 2026-12-24 | have it; clean-edge rotation against ours not measured |
| `/tools/sprite-sheet-slicer`, `/tools/sprite-sheet-maker`, `/tools/sprite-sheet-to-gif` | 2026-12-24 | have it |
| `/ai-tileset-generator`, `/ai-sprite-sheet-generator`, `/ai-pixel-art-animation-generator`, `/rd-flow` | 2026-12-24 | hex tiles and a 3 x 3 direction sheet stay open |
| `/app/guide`, `/app/guide/api` | 2026-12-24 | have it, or comfyui-gen's |

Not for pixelwright: the 3D generator pages (polywright), pricing, comparisons and account pages.
