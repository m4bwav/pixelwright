# A cutter for interface sheets: what was measured (2026-12-25, 1.51.0)

Item 5 of 2026-12-25-remaining-ideas-queue.md. Program for the picture: 2026-12-25-wiki-verify-uikit.py.

## Sheets

A layout of 16 parts on 256 x 192 (panel, three button states, bar, two check boxes, slot, tab, six icons) was drawn as flat
boxes on magenta, enlarged four times and restyled by FLUX Klein (distilled, 16 steps, 11 to 13 s): oak, science fiction and
candy, two seeds each. Then `snap --scale 4 --offset 0,0` and `bg --key auto`. The sixth sheet, pale pink on magenta, was refused by
`bg` because the subject is too near the background; such a skin needs a green ground.

| Sheet | parts over their rectangle | most | plain cut slices through | `uikit` |
|---|---|---|---|---|
| oak 1, 2 | 2, 4 | 1, 3 px | 2, 4 parts | 16 of 16 whole |
| science fiction 1, 2 | 2, 4 | 1, 1 px | 2, 4 | 16 of 16 whole |
| candy 1 | 6 | 1 px | 6 | 16 of 16 whole |

Hence the default `--reach` of 3 px. The baseline `items` cannot take such a sheet: it asks for rows and columns of equal cells.

## What the model gets wrong

- States: in the layout normal, hover and pressed had three clearly different greys. In 4 of 5 sheets at least two came back with
  one look. The hint compares colours averaged over 8 x 4 fields, so wood grain does not count. Two states under 3.5
  (OKLab x100, mean of the fields) are named. The check box with and without its tick measures 4.0 to 13.5.
- `snap` without `--scale` finds no grid on these sheets. The size is known, so give it.

## Open

- Margins of textured panels: no two columns of a generated oak panel are equal, so `nineslice` finds nothing. The template carries
  the margins, and `will_smear` says how many lines differ. An engine that tiles the middle shows a seam there.
