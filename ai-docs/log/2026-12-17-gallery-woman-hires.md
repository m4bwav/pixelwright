# 2026-12-17 Effects catalog: woman sprite, larger GIFs

- `.github/make_effects.py`: a 32x48 woman in a blue dress (`woman(lf, rf, bob)`, neck 16 / chest 21 / hips 28) replaces the 16x24 knight in glitch, idle-breathe, palette swaps, sleep-breathe, parallax (layers now 192x96) and the mirrored walk cycle (was a stick figure).
- `gif()` now scales every GIF to at least 384 px on its long side (`MIN_SIDE`).
- Fixed: the script deleted every GIF in the folder first, which wiped `snow.gif` (made elsewhere). It now only overwrites its own.
- Wiki rebuilt and captions/commands updated (wiki commit 849c9e1). PR #157.
