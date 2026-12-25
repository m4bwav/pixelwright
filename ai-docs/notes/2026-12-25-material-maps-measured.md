# Material maps: what was built and what was not (2026-12-25, 1.54.0)

Item 8 of 2026-12-25-remaining-ideas-queue.md. Program: 2026-12-25-wiki-verify-materials.py (picture).

`normals --materials file.json` writes, beside the normal map, a packed map (red glow, green roughness, blue metal) and the glowing
pixels alone. Materials are given per colour, with a box when two parts share a colour. Nothing is guessed.

Set before building: every pixel's value exact, a mistyped colour named, and in a dark scene something the normal map alone
cannot show.

- Values are exact on the test's sheet of two cells, and the normal map stays byte for byte.
- A colour the sprite lacks and pixels in two materials fail the command.
- A guard with a lantern, lit by one weak lamp: flame 49 to 190 (mean of the channels; 190 is its own colour), brightest pixel of the
  steel helmet 123 to 255, a trim in the flame's colour outside the box unchanged.

Baseline: `swap --map` can paint a packed map when all colours are listed. It has no box, no default and no preview.

## Channels, read on 2026-12-25

| Engine or format | What the document says |
|---|---|
| glTF 2.0 specification | green holds roughness, blue metalness; red is free for occlusion |
| Unity 6000.0 manual, 2D secondary textures | `_NormalMap` and `_MaskTex`; a light can multiply by or add with the mask's red |
| Godot class reference, `CanvasTexture` | a normal and a specular texture, each its own picture; no emission |

So red for glow suits Unity's 2D mask, green and blue follow glTF. For Godot the glowing pixels go on a second sprite above the first
that no light darkens. None of the maps was tried in an engine here.

## Not built

- Depth: `normals` makes its shape from the silhouette and the painted light, and a depth map would be the same guess in another
  file. No sprite or engine here asked for one.
- Materials guessed from colours: a yellow pixel can be a flame or a trim, as in the picture.
