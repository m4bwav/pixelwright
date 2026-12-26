# Continue: build or rule out the remaining Retro Diffusion ideas

The ideas in the queue no longer wait for a project. Work through them now, in order, until none is open.

Load state: AGENTS.md, ai-docs/HANDOFF.md, the queue ai-docs/notes/2026-12-25-remaining-ideas-queue.md (every item with what
exists, where to start and when to drop it), LEARNINGS.md L-110 and L-111, and skills/pixelwright-make/SKILL.md. Work in
your own worktree off origin/main.

For the first open item, and then the next:
1. Search `pxw.py`, both skills, RESEARCH.md, the CHANGELOG and ai-docs/notes first. The queue says what was known when it was
   written; the code decides.
2. Measure before building: the plain baseline on real sprites, sheets or tiles, and on a few plain drawings. Write down
   the number that would count as better, before there is a result.
3. Build it fresh with numpy and Pillow; copy no code, text or pictures. Draw the fixtures in code and prove that the test
   fails on the fault. Extend an existing command before adding a new one.
4. Test with the command's defaults, as a user runs it, against the true answer and not only against the previous
   version's output. Both slips hid item 1.
5. Write the wiki example while the pull request is open, on fixtures that are not the test's, and look at the picture.
6. Keep it only if it beats the baseline. If not, record the numbers and mark the item ruled out. Both count as done.
7. One release per item that ships: all tests, every CI check finished, merge, confirm that it is merged, tag, release,
   wiki, installed plugin. Then mark the item in the queue with date, version and note, and go on to the next one.

An existing command keeps its output byte for byte unless the CHANGELOG says why it changed. After every
edit of `snap` run all of its benchmarks again on a frozen copy: 2026-12-26-single-bench.py, 2026-12-25-sheet-bench.py,
2026-12-25-snap-bench.py and 2026-12-25-bent-bench.py in ai-docs/notes, with real folders for `--natives` and `--pictures` (how to get them:
ai-docs/log/2026-12-25-snap-sheets-1542.md). Programs that produced a number go into ai-docs/notes with folders as arguments, not into a temporary folder.

Do not stop after one item. Hand over when the context is getting full or nothing is open. Decide small questions yourself
and say so; put a question that only the owner can answer on an askwright page and carry on with the next item. Nothing is
bought, no account is made and no hosted generator is called. Pictures for tests come from local models or are drawn.

Stop when no item in the queue is open. After that, a session that finds nothing open says so and ends.

Before ending: remove your worktree and merged branches, run the wrap-up, update the queue and ai-docs/HANDOFF.md, and print
the same start command:
`Execute ai-docs/plans/2026-12-25-remaining-ideas-continue-prompt.md`
