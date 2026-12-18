# 2026-12-18 Gallery: neonrain (1.39.0)

- Effects catalog section 46 "Neon rain into a mirrored pool" (wiki commit 11fffba): `neon_city()` in `.github/make_effects.py` draws a 96x52 night street with six neon signs; `neonrain --floor 34 --drops 100 --depth 1 --seed 3`, 40 frames at 60 ms, 576 px wide.
- Also in the wiki Gallery, Home count (forty-six), Recipes (living-scene paragraph) and a README row.
- Gotcha: the catalog's `street()` has one lamp colour, so neonrain warns "under 4 colours: reads as plain rain". A neon scene needs four or more distinct lit colours.
- 160 drops at this size looked like confetti; 70 to 100 reads as rain. `--depth 1` fills the whole street with reflection.
- The continue prompt's harvest source has no open `left:` lines; nothing else left for the gallery.
