# Shading order and materials
<!-- harvestwright: rappenem-pixel-materials https://www.artstation.com/rappenem tier - 2026-12-22 (Matthieu Rappeneau's tutorial cards, 2024-2025; all rights reserved: method only, written fresh, no art or colours taken) -->

Back to [SKILL.md](../SKILL.md). For drawing or repairing one item by hand or in code, 24 to 64 px. Of
seventeen cards that each build one thing step by step, the solid ones share this order; the table says what a material
changes and where cloud, flame, bubble and drop leave it. The order is the artist's practice, not a tested result.
Where a card departs from a rule of this plugin, the rule is the default and the card is marked **variant**.

## The order

1. **Outline and one flat base colour**, in the middle of the ramp. Get the silhouette right here.
2. **One light, two or three flat values.** Pick the light's side first. A flat face takes one value; a round form
   takes a light patch toward the light, not a ring along the outline (that is pillow shading).
3. **Inner lines.** Default ([recipe](recipe.md), "Coloured inner lines"): a darker shade of the darker neighbouring
   fill, and dark between very different shapes. **Variant**, for faces of one material on a small solid item: no line,
   the change of value is the edge. If two faces then merge, put the line back. The outer outline stays.
4. **Second shadow, inside the first.** On a round form the darkest band sits where light turns to shadow, and the far
   rim is lighter again. On the sphere card the greys run 176 in the light, 98 at that band, 164 at the far rim. So a
   shadow must not simply darken all the way to the rim.
5. **Highlights, then the outline.** Default: the outer outline stays black, always on light or busy backgrounds.
   **Variant**, on dark or neutral ones: a dark shade of the fill next to it, lighter on the lit side (`selective`).
   Match the set's existing sprites either way.
6. **Specular**: a few near-white pixels, on an edge or a curve facing the light, on shiny materials only.
   White is for metal and gem glints (and ice); any other shine is a lighter tone of the material.
7. **Shift the hues**, after the values work: shadows lean one way, lights the other, holes and cracks a third.
8. **A second, weaker light from the opposite side below**, as a thin strip inside the shadow in another hue. The metal
   card calls this the step that matters most; crystal, gem, gold, slime, potion, ice, sword and sphere all have it.
9. **Clean up**: stray pixels, a few pixels of anti-alias, then wear or sparkles.

Work in greys up to step 6 when unsure: if it does not read in grey, hue will not save it.

## What changes per material

| Material | Do | Hue shift (dark to light) |
|---|---|---|
| Stone | chip the corners before shading; a crack is a dark line with a lit pixel row on its far side from the light; a few holes; no specular | blue-grey shadow to faintly warm light |
| Steel | darkest band at the turn, blocky highlight, small specular, strong cool strip on the far side; scratches last | default: cool, greyer lights and warm, more saturated darks; **variant**: blue throughout, nearly grey in the middle |
| Gold | slanted light bands across the lit face, near-white along the lit edge, a light strip low in the darkest face | red-brown to yellow; lights stay strongly coloured |
| Crystal, cut gem | draw the facets first, one value each; facet edges are **light** lines, not dark ones; diagonal bands inside a facet; white facet next to a dark one | wide: purple or blue shadows on a red stone |
| Polished round stone | small light patch with a specular in it; the strongest colour glows at the rim opposite the light | toward the glow's hue |
| Wood | grooves run the whole length, vary in width and break off; a lit row beside each groove; finer grain last; barely any specular | purple-brown to orange-brown |
| Ice | broad planes; soft second shading inside the shadow shapes; the glow comes from inside, low and away from the light | deep blue to cyan to white |
| Glass with liquid | two outlines a pixel or two apart are the glass; liquid darkest at the bottom; the highlight, a lighter tone by default (**variant**: white), follows the curve of the glass and crosses the liquid | cool glass against the liquid's own ramp |
| Water, wave | foam is a shape of its own with trails running back along the flow; lighter patches inside the dark body | deep blue to green-blue to white |
| Drop on a surface | dark on the side **near** the light, bright on the far side; a bright spot inside the cast shadow | the surface's own ramp |
| Bubble | almost empty: light outline, curved highlights at two opposite edges, the floor reflected at the bottom | small spots of pink, yellow and cyan at the rim |
| Slime | as a sphere, plus a strong strip of the second light low on the far side, spilling into the cast shadow | one hue, wide in value |
| Cloud | round lumps lit on one side, one flat shadow colour along the base, thin wisps in a colour near the sky's | blue to violet to white |
| Flame | no outline and no light side: nested shapes, each hotter one smaller and lower, white core at the bottom, one darker colour at the tips, loose embers | red tips to yellow to white |

Gold is the exception to `ramp --check --material metal`, whose warnings about warm or colourful lights follow a steel
convention: read them as "is this meant to be gold?".

## A dull sprite

Change one thing about a finished base instead of redrawing it. For rocks, stumps and blades the cards use: a chip, crack,
split or hole; moss, mushrooms, tall grass or snow; dirt, rust or blood; ore, runes or a carved pattern; a rim light or
a coloured back light; small copies of itself at the base; heat (glow from the cracks or the tip). Each is also a cheap
way to make a set of variants from one sprite.
