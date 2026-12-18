# 2026-12-17 Gallery: the 1.37/1.38 motion effects

- Effects catalog grew from 31 to 45 sections (wiki commit f4af4e8): every effect added in 1.37 and 1.38 now has a scene drawn in `.github/make_effects.py` `main4()`, 24 frames at 20 fps.
- Every catalog GIF is now at least 512 px on its long side (`MIN_SIDE`).
- README, wiki Gallery and Recipes (new "A living scene from one still") show them.
- Gotchas: `spin` takes the region's bounding box as the ball, so give it a disc `maskImage`, and keep outlines outside it. `bolt`'s flash fills its whole region; mask the sky. Regions take `maskImage` (white = in), not `mask`.
- The spin's far side is the front mirrored, so the 3/4-turn frames show a smeared seam; it is how the effect works, not a fixture bug.
