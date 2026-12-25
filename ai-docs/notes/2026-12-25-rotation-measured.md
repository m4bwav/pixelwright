# Clean-edge rotation: measured and dropped (2026-12-25)

Item 9 of 2026-12-25-remaining-ideas-queue.md. Program: 2026-12-25-rotate-bench.py.

The idea behind clean-edge shaders is to read the slope of a staircase (1:1, 2:1, 1:2) and turn the slanted edge instead of the
steps. Written fresh from that idea; the published shader itself was neither read nor run. Set before the first run: at least
1.5 points more pixels right than `rotate` at each angle, and no more lone pixels.

120 drawn figures (discs, diamonds, boxes, lines of 1 px), turned, against the same figure drawn already turned:

| Way | right at 15, 30, 45 degrees | back at the start | lone pixels more than true |
|---|---|---|---|
| nearest | 87.6, 87.6, 87.6% | 97.0, 95.2, 94.7% | 0.18, 0.17, 0.60 |
| `rotate` (Scale2x three times) | 89.6, 89.5, 89.6% | 95.4, 95.1, 95.2% | -0.05, -0.15, 0.05 |
| slopes | 89.6, 89.6, 89.6% | 96.7, 96.2, 96.0% | 0.11, 0.03, 0.22 |
| slopes, commonest of 25 samples | 89.9, 89.9, 90.0% | 96.6, 96.0, 96.1% | -0.05, -0.03, 0.23 |

0.3 to 0.4 points at best, with more lone pixels at 30 and 45 degrees. `rotate` stays as it is. One pixel in ten is wrong with every
way, so a turned sprite needs a look and a touch by hand whatever turned it.
