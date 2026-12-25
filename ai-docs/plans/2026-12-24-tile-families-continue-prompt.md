# Continue: gaps found in Retro Diffusion's public posts

**Finished 2026-12-24**: gaps 1 to 5 are shipped or ruled out. Next: 2026-12-24-retro-diffusion-blogs-continue-prompt.md.

Load state: AGENTS.md, ai-docs/HANDOFF.md, ai-docs/notes/2026-12-24-retro-diffusion-public-posts-harvest.md, and
skills/pixelwright-make/SKILL.md. Work in your own worktree off origin/main.

Order of work, one release each:
1. Gaps 1 and 2 together: tile families, their gate, the extra tile faults and the patch preview.
2. Gap 3: try comfyui-gen's layered model as the mask source for `pxw.py layers`, on real sprites. Adopt only if the cuts
   follow the art; otherwise record the result.
3. Gap 4, then gap 5. Gaps 6 and 7 wait for a project that needs them.

For each: search pxw.py first, write it fresh, draw fixtures in code, prove the test fails on the fault, show the effect on
a real sprite or tile, and compare against the simplest baseline. Drop what does not beat it and say so in the note.
Check `.aseprite` output with ai-docs/notes/2026-12-24-aseprite-app-check.py.

Stop when gaps 1 to 5 are each shipped or ruled out. A pasted Retro Diffusion email is new input: compare it the same way
and add its gaps to the note.

Before ending: wait for every CI check, merge, tag, release, update the wiki, run the wrap-up, update ai-docs/HANDOFF.md,
and print the same start command:
`Execute ai-docs/plans/2026-12-24-tile-families-continue-prompt.md`
