# A painted transparency checkerboard: what was measured (2026-12-25, 1.47.0)

An image model without real transparency paints the grey and white squares when asked for a transparent background. `bg`
took one background colour within a tolerance of 40 (OKLab x 255). White against #CCCCCC is 39.5 apart, so the usual
board sat right on that edge.

## On drawn boards
68 sprites and crops, overlap with the true outline (1 is perfect), before and after. JPEG means blur of 1 px and quality 80.

| Board | native | enlarged 6 times | JPEG |
|---|---|---|---|
| white / #CCC | 0.94 to 0.97 | 0.96 to 0.97 | 0.82 to 0.94 |
| white / #BFBFBF | 0.40 to 0.98 | 0.39 to 0.98 | 0.54 to 0.93 |
| #CCC / #999 | 0.39 to 0.99 | 0.39 to 0.99 | 0.54 to 0.93 |
| #999 / #666 | 0.39 to 0.98 | 0.39 to 0.98 | 0.47 to 0.91 |
| white / #EEE | 0.96 to 0.99 | 0.97 to 0.99 | 0.94 to 0.95 |
| #333 / #222 | 0.88 to 0.99 | 0.87 to 0.99 | 0.76 to 0.94 |

On the dark board the gain is black outlines that the wide tolerance used to clear.

## On rendered boards
Eight pictures from a local model with prompts asking for a transparent background: a board in all eight, faint in six,
dark in one, uneven squares in one. The old cut managed seven, since most boards were faint. The new one manages all
eight on the full-size render. Snapped first, the white ghost lost its body through gaps in its thin outline: cut first.
Hosted models that paint stronger squares were not tried (none is called from here).

## False alarms
1,500 pictures without a board (backgrounds, tile sheets, sprites, photos, renders): none. Before the upper limit of 100
there were 13, all with greys more than 110 apart.

## Limits
- Squares closer than 10 are left to the plain cut. At 6, two chips went missing from a grey ring.
- A white or grey part without an outline that touches the board goes with it.
