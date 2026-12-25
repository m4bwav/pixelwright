# 2026-12-25: the remaining ideas become a work queue

- The open lines of the Retro Diffusion harvest no longer wait for a project. Queue:
  ai-docs/notes/2026-12-25-remaining-ideas-queue.md; prompt: ai-docs/plans/2026-12-25-remaining-ideas-continue-prompt.md.
- ai-docs/notes/2026-12-25-snap-bench.py keeps the programs behind the 1.48.1 numbers. It gives the same figures for the 900
  drawn sprites (0.637, 0.460, 0.353 before; 0.727, 0.597, 0.487 after).
- Its first run on finished sprites showed an old fault: `snap` with its defaults halves 10 of 12. The earlier checks compared
  with the previous version or ran with the run-length fallback off, so they could not see it. First in the queue.
