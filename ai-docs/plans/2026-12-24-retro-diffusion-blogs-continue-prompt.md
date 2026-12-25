# Continue: the rest of Retro Diffusion's blog into pixelwright

Load state: AGENTS.md, ai-docs/HANDOFF.md, the reading list ai-docs/notes/2026-12-24-retro-diffusion-reading-list.md (what
is read, what is next), ai-docs/notes/2026-12-24-retro-diffusion-public-posts-harvest.md (gaps found so far and how each
ended), and skills/pixelwright-make/SKILL.md. Work in your own worktree off origin/main.

Each session:
1. Read https://retrodiffusion.ai/robots.txt, then https://retrodiffusion.ai/blog. Add any post that is missing from the
   reading list. Never open a path that robots.txt disallows (on 2026-12-24: `/store`, `/app/guide/aseprite`, `/app/` except
   `/app/guide`, `/login`).
2. Take the next unread lines of the list, in its order, and read each page in full, its pictures and their captions too.
   Write down what it says that can be checked: numbers, limits, order of steps, what they tried and dropped. These are a
   vendor's claims until measured here.
3. For each idea, search `pxw.py`, both skills, RESEARCH.md and the harvest notes first. Sort it: have it, have it but
   theirs may be better (compare), gap, not pixelwright's (name the plugin), or not worth it (say why). Mark the page's
   line in the list as read, with the date and what came of it.
4. Build the gaps, best first, one release each. Write everything fresh from the idea; copy no code, text or pictures. Draw
   fixtures in code, prove that the test fails on the fault, compare with the simplest baseline, and show the effect on a
   real sprite, sheet or tile. Drop what does not beat the baseline and record that.
5. "Theirs may be better" gets a measurement on our own images before any change. An existing command keeps its output byte
   for byte unless the CHANGELOG says why it changed.

Nothing is bought, no account is made and no hosted generator is called. A pasted Retro Diffusion email or link is a new
line in the list.

Stop when every line of the list is read and every gap is shipped, ruled out or waits for a project that needs it. After
that, a session that finds no new post says so and ends.

Before ending: wait for every CI check, merge, tag, release, update the wiki, update the installed plugin, run the wrap-up,
update the reading list and ai-docs/HANDOFF.md, and print the same start command:
`Execute ai-docs/plans/2026-12-24-retro-diffusion-blogs-continue-prompt.md`
