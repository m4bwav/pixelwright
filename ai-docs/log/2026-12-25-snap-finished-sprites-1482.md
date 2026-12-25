# 2026-12-25: `snap` leaves finished sprites alone (1.48.2)

- Queue item 1. The fault was in all three ways to find a grid, not only in the run-length fallback; plain drawings showed it.
- Fix: detail one pixel wide marks a sprite at its own size. Numbers, thresholds and what stays open:
  ai-docs/notes/2026-12-25-finished-sprites-measured.md.
- `pxw.py find --study` on a folder of 170 pictures ran out its 30 minutes in the background; ask for more time or fewer files.
