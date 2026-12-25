# Ramps by touching colours: what was measured (2026-12-25, 1.53.0)

Item 10 of 2026-12-25-remaining-ideas-queue.md. Programs: 2026-12-25-touching-ramps-bench.py (table),
2026-12-25-wiki-verify-step.py (picture).

`swap --step` took the nearest hue and chroma that is lighter or darker. Two materials of a like colour got mixed: gold
stepped up into skin, a red robe into skin. The bands of one material lie side by side, so the shared border tells them apart.
Set before the first run: 10 points more steps right than today.

Drawn sprites of 3 to 6 shaded parts, each with its own ramp of 3 to 5 steps, half of them close in hue, half of the sprites
outlined. For each colour, is the next lighter and darker one right, and does the end of a ramp stay?

200 sprites not used for tuning:

| Way | step inside a ramp | end of a ramp stays | both |
|---|---|---|---|
| hue and chroma (`--by colour`, until 1.52) | 53% | 71% | 58% |
| the same, only when the way back leads here | 48% | 83% | 58% |
| shared border as a bonus | 96% | 73% | 90% |
| both, as shipped | 95% | 93% | 94% |

The three weights were the best of 45 sets on 150 other sprites (94%).

27 cut-out game sprites have no known ramps, so they were looked at: caps, skin, blue shells and yellow cloth keep their
material, where the old way turned skin white and cloth to skin. More pixels stay as they are, because a ramp's end no
longer jumps to another material: `+1` changes 82% of the pixels (98% before), `-1` 55% (73%).

## Limits

- About one step in twenty is wrong. In the wiki's picture the darkest fur tone goes to the red robe it lies on. The output
  lists every step under `steps`.
- A colour used in two materials belongs to one ramp only.
- With `--palette`, and above 1,024 colours, the old way is used.
- Not done: ordering palette pictures or `ramp --check` by this. No sprite asked for it.
