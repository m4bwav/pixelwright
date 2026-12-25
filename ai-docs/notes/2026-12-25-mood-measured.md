# Colours and mood from a reference picture: measured and dropped (2026-12-25)

Item 7 of 2026-12-25-remaining-ideas-queue.md. Program: 2026-12-25-mood-bench.py (writes the comparison picture too).

Set before the first run: at least 98% of the visible light steps keep their order, fewer colours merge than with nearest match, at
most half of the distance to the reference's colours is left, and the pictures look better than the baseline's.

40 cut-out sprites on six drawn scenes (dusk, night, forest, desert, ice, poison), averages:

| Way | light order kept | pairs merged | distance left |
|---|---|---|---|
| nearest colour of the reference (`palette`) | 78% | 24% | 58% |
| `swap --ramp` with the reference's colours | 98.5% | 1.1% | 38% |
| multiply by the reference's mean colour, brightest channel at 1 | 98.3% | 0% | 87% |
| half and half with the mean colour | 98.7% | 0% | 72% |
| mean and spread of OKLab carried over | 99.6% | 0.4% | 48% |
| the same with black held in place ("mood") | 100% | 0% | 49% |

The last way passes the three numbers and loses by eye. On bright references (desert, ice) it lifts dark outlines and clothes to
pale tones and the figure fades into the ground. The plain multiply keeps outline and materials there, and looks the same or
better at dusk and at night. So the distance to the reference's colours is the wrong yardstick: a character should not have
the colours of the landscape, only its light. `swap --ramp` turns skin yellow at night.

What to do instead: multiply every palette colour by the scene's mean colour divided by its brightest channel, and apply it
with `swap --map`, one map for all sprites of the scene. That is arithmetic, not a command.
