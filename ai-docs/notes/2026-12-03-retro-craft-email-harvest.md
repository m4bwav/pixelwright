# Retro Craft email harvest (2026-12-03)

Source: Retro Diffusion marketing email "Meet Retro Craft: Minecraft-style 2D & 3D assets" (3 Dec 2026) and its five images. Marketing only: no code, no model details. What follows is product ideas we build our own way, not copied work. Retro Craft's own note says it is not affiliated with Mojang; our features stay generic "blocky voxel style", no Minecraft branding.

## What they ship (and price, as a market signal)
- Items at 16, 24 or 32 px, same subject across sizes ($0.03).
- Seamless block textures ($0.03); full 6-face blocks folded from ONE cross-shaped texture sheet ($0.05).
- Blocky (cuboid) mobs, held weapons, block models with skins, rigged, $0.50; animation clips (rest/idle/walk) $0.15.
- Live preview in shaded scenes (overworld, cave, forest, empty); exports: Blockbench .bbmodel, Bedrock .mcaddon, Java block model JSON, glTF, GIF, video.
- Explore gallery: every asset keeps its prompt + settings, "Use these settings" to remix.

## Gaps against our plugins (checked by grep 2026-12-03)
1. pixelwright: no cube-net (cross layout) sheet -> 6 faces split, seam check across folded edges, preview of the folded cube. Strong, cheap, stdlib-friendly. Candidate `pxw.py cubenet`.
2. pixelwright: no "size ladder" (redraw one item at 16/24/32 with a shared palette, not a resize). Candidate `pxw.py ladder` that checks palette and silhouette agree across sizes.
3. pixelwright: seamless exists; add a wrap-tile check for block textures (left/right, top/bottom edge diff) if not already part of it.
4. polywright/threewright: no box-UV cuboid character path (cuboids + per-cuboid box UV skin + bone per part) and no .bbmodel or Java block JSON writer. glTF already covered. Candidate: polywright `cuboid` target + bbmodel export.
5. Preview scenes: a fixed set of lit backdrops for judging assets (threewright viewer preset).
6. Recipe sidecars: save prompt + settings next to each generated asset so it can be re-run (check artwright/pixelwright already do this).

Order: 1, 2, 4, then 5-6.

## Decision (Mark, 2026-12-03)
Blocky characters are not needed for a current game, but Mark plans Minecraft mods later. Item 4 is parked until a mod starts. When one does, .bbmodel, Java block JSON and Bedrock add-on exports are in scope as plain export formats, with no Minecraft branding in plugin names or READMEs. Items 1-3 go ahead now (also useful for mod blocks and items).

## Done (2026-12-03, 1.1.0)
Items 1-2 shipped as `pxw.py cubenet` and `pxw.py ladder` (BlockTest). Item 3 was already covered: `tile` reports `seam_ratio`. Item 4 parked (above). Items 5-6 belong to threewright/artwright; not started.
