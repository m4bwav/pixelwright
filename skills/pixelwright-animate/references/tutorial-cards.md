<!-- harvestwright: saint11-gif-tutorials https://saint11.art/blog/pixel-art-tutorials/ blog - 2026-12-05 (tutorial: layout conventions only; written fresh) -->
# Tutorial cards (animated GIFs for a README or wiki)

Pixel artists teach in square animated cards: a title band, a few labelled panels that each loop their own
example, two or three short notes per panel with the key word highlighted, and do/don't tags. `pxw.py tutorial`
renders one from a JSON spec, so a plugin page, README or wiki can show a technique moving instead of
describing it. Layout conventions harvested from saint11's tutorial cards
(https://saint11.art/blog/pixel-art-tutorials/); no art, text, font or palette was taken from them.

```sh
python pxw.py tutorial card.json out --name hit-flash --scale 2
```

Output: `out/<name>.gif` (the loop), `out/<name>.png` (a still, `--still N` picks the frame), `out/<name>.json`
(the report, with a markdown line to paste).

## Spec

```json
{
  "title": "HIT FLASH",
  "subtitle": "swap, then *invert*: no new colours",
  "size": [256, 256],
  "layout": "rows",
  "ms": 100,
  "footer": "made with pxw.py tutorial",
  "palette": {"accent": "ffb000"},
  "panels": [
    {"label": "IDLE", "art": "idle.gif", "notes": ["Chest rows *widen*."]},
    {"label": "HIT", "art": ["a.png", "b.png"], "hold": {"0": 3}, "notes": ["..."]},
    {"label": "AVOID: BLUR", "tag": "dont", "art": "render.png", "notes": ["..."]}
  ]
}
```

- `art`: a GIF or WebP (all frames), one PNG, a PNG strip with `cols` (and `rows`), or a list of PNGs. Paths
  are relative to the spec. `hold` repeats a frame (`{"0": 3}` shows frame 0 four times): hold the key pose.
- `layout`: `cols` puts panels side by side (art over notes; default for 3 or fewer), `rows` stacks them (art
  left, label and notes right). `scale` on a panel caps its art's integer scale.
- `*word*` draws a word in a highlight colour (the panel colour in the title band, the accent elsewhere). `tag`: `do` or `dont`.
- Palette keys: bg, panel, band, ink, accent, muted, good, bad, title_ink (hex).

## Gates (exit 1 with every error listed)

- Title and footer fit one line; every label fits its panel; notes fit under (or beside) the art.
- Art draws at a whole scale of 1 or more in its box, never resampled. Too big: fewer panels, shorter notes or
  a bigger `size`.
- The loop is the least common multiple of the panels' frame counts, so every panel loops cleanly; over
  `--max-frames` (240) it is cut to the longest panel and a warning says which panels restart early.
- 256 colours or fewer across all frames: one exact palette, no dither. More (a blurred render in a panel):
  a warning, the GIF keeps 256.
- Warnings: a loop under 0.6 s, a GIF over 5 MB.

## Craft (from the cards)

- Native size 256x256 (or 512 for dense cards), shown at 2x; one card teaches one idea.
- One dominant hue on a dark ground, one bright accent for key words; the art keeps its own palette.
- Short loops per panel (60 to 130 ms a frame); hold build-up steps and text frames 1 to 3 s.
- Show the method moving: before and after, wrong next to right, a frame strip under the loop.
- Credit line at the bottom: the tool or the author, one line.
