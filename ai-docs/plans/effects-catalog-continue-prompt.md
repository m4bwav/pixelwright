# Continue prompt: grow the wiki Effects Catalog by 10 effects a round

Run this from the pixelwright repo clone. It stays the same from one session to the next: progress goes in `ai-docs/HANDOFF.md` (create it if it's missing) and in new dated files in `ai-docs/log/`.

## Load state

1. Read `AGENTS.md`, `ai-docs/HANDOFF.md` if present, and `ai-docs/log/2026-12-05-wiki-effects-catalog*.md` (gotchas from earlier rounds). HANDOFF says how many effects are live.
2. Read `.github/make_effects.py` (the generator) and the wiki page `Effects-Catalog.md` in the `pixelwright.wiki` clone next to this repo (`git pull` it first).
3. Run `python skills/pixelwright/scripts/pxw.py --help`, then `-h` on each candidate command before calling it. Never guess flags.

## The goal

Add the next 10 effects (the next ten section numbers) to the catalog, each one a GIF that shows off something pixelwright does, made by a `pxw.py` command run from `make_effects.py`. Already live (don't repeat): flash, shine, glitch, idle-breathe, stack, rotate spin, normals light, palette/swap, parallax, anim cleanup, breathe, cycle-mirror, shadow, nineslice, carve+stack, pixelize, ladder, iso+isocircle, tutorial, strike.

Candidates to check (pick the best; skip one that won't animate well; strike out what goes live). Remaining from round one: buildup/assemble/collapse, squash, dirs, tileset, make. Also check `--help` for others (cubenet, font, lines, ysort, overlap, legible, loopcheck, fxcheck, mask, ramp, isolines, gait):
- `breathe` (a sleeping loop from a lying-down frame)
- `cycle-mirror` (half a walk cycle mirrored into a full one)
- `buildup` / `assemble` / `collapse` (a building going up or crumbling down; read their brief/plan formats in the skill references first)
- `squash` (a bouncing blob checked by the squash/stretch gate; draw the frames, show the gate passing)
- `dirs` (an eight-direction turnaround)
- `iso` + `isocircle` (a top-down tile turning into a 2:1 iso tile, or iso shapes)
- `tutorial` (an animated tutorial card)
- `shadow` (a drop shadow under a hopping prop)
- `ladder` (one item at 16/24/32 shown growing)
- `tileset` / `nineslice` (a 9-slice panel stretching)
- `carve` (four views into a slice strip, then `stack` turns it)
- `make` (a render snapping to clean pixel art, as a before/after animation)
- `strike` (attack timing frames: startup, smear, follow-through)
- `pixelize` (flat hi-res art turning into pixel art)

## Rules

- Sprites are drawn in code inside `make_effects.py` (no image files in the repo; see AGENTS.md). GIFs go to `../pixelwright.wiki/images/effects/` only.
- Gotchas so far: shine, glitch and anim write a sheet JSON, so use `sheet()`; `stack` wants a vertical strip; `parallax` needs an output folder; `rotate` keeps the canvas size, so pad first; dark outlines vanish on the dark background (pass a light `bg=`); hollow slices let a lighter interior show through in a stack.
- Look at every GIF before shipping: build a contact sheet of about 5 frames per GIF and Read it. Fix anything odd.
- If an effect is partly done by the script and not by pxw, say so on the page (as section 7 does).
- Wiki: add the new sections in the same format, extend the grid at the top, update the version and date line. Commit and push the wiki.
- Repo: work in your own worktree (`git worktree add ../pixelwright-fx2 -b fx2 origin/main`), run `python tests/check_skills.py`, open a PR, and merge it yourself (docs script only, no version bump). Remove the worktree afterwards.
- A real pxw bug found on the way: log it as a new dated file in `ai-docs/log/`. Fix it only if the fix is small and gets a test (see AGENTS.md), with a version bump and a CHANGELOG entry.

## Stop points

Stop when this round's 10 are live on the wiki (or no candidate left that animates well), or earlier if a command needs a decision from Mark (put that on an askwright page, not in chat).

## Hand-over

Update `ai-docs/HANDOFF.md` with what's done and what's left, run the evergreen-wrapup skill, then end the reply with:

`Execute ai-docs/plans/effects-catalog-continue-prompt.md` (start the session in the pixelwright clone)
