![pixelwright](.github/images/banner.jpg)

# pixelwright

Pixel art an AI agent can make and animate without guessing. Code makes the pixels, exact gates prove them, and a
human picks on a click page. Formerly **spritewright**, which did the animation half.

- **Make.** An image model paints something that looks like pixel art: thousands of colours, a block size that
  wanders, soft edges, a background. `pxw.py make` snaps it to its true grid (scale and offset found, fractional
  scales too, one pixel per block by mode), clears the background, locks the colours to a palette (PICO-8, a
  `.hex` or `.gpl` file, or every colour of the sprites it must sit beside), fixes stray pixels and doubled
  outlines, adds a selective outline, crops to a power of two or an engine size, and makes tiles wrap.
- **Animate.** Describe what moves (a furnace that flares, a drill that plunges, a building that rises and powers
  on); the frames are made in code from the still, inside region masks. The rest frame equals the still byte for
  byte, nothing outside the regions changes, and every colour comes from the still's palette.
- **Gated.** Make: palette, budget, binary alpha, size, tile seam. Animate: rest frame, outside-mask changes,
  alpha, new colours, a "noticeable" floor, the loop seam. Both run artwright's `aw.py pixel` when it is installed.
- **Small.** One Python script, numpy and Pillow, no model weights, no network calls.
- **Works with Aseprite.** Exports `.aseprite` files with frames, timings and tags, and reads back what a person
  changed by hand. Aseprite itself is optional.
- **Ships.** Engine atlases, tilesets with a tilemap, normal maps, drop shadows with feet
  anchors, 9-slice checks and TTF fonts from a glyph sheet.

Version 1.0: the commands, the make recipe and the animation brief are stable, and a breaking change now waits
for 2.0.

## What it does, in pictures

Every picture here is drawn in code and run through `pxw.py`; nothing is hand-touched. They are kept in the wiki so the plugin stays small.
[make_gallery.py](.github/make_gallery.py) and [make_effects.py](.github/make_effects.py) rebuild them all.
More in the wiki: the [Gallery](https://github.com/m4bwav/pixelwright/wiki/Gallery) (every picture) and the
[Effects catalog](https://github.com/m4bwav/pixelwright/wiki/Effects-Catalog) (forty-six effects, each with its command). [Checks and repairs](https://github.com/m4bwav/pixelwright/wiki/Checks-And-Repairs)
shows what the checking commands find, drawn by [make_checks.py](.github/make_checks.py).

| An image model's "pixel art" | `make`: 32x32, 7 colours, clear ground | `palette --palette pico-8` | `rotate --deg 30` (RotSprite) |
|:---:|:---:|:---:|:---:|
| ![blurred render](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/recipes/make-render.png) | ![made sprite](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/recipes/make-sprite-8x.png) | ![PICO-8](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/recipes/palette-pico8-8x.png) | ![rotated](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/recipes/rotate-30-8x.png) |

| `normals --relit`: source, normal map, lit | `idle-breathe`: chest moves, head and feet fixed |
|:---:|:---:|
| ![normals](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/recipes/normals-relit-6x.png) | ![idle breath](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/recipes/idle-breathe-8x.gif) |

| A grass texture, tiled 3x3 | after `tile`: no seams | then `iso`: a 2:1 diamond | `ramp --base 3a7bd5` |
|:---:|:---:|:---:|:---:|
| ![seams](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/recipes/tile-before-3x3.png) | ![wrapped](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/recipes/tile-after-3x3.png) | ![iso](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/recipes/iso-4x.png) | ![ramp](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/recipes/ramp-blue.png) |

Effects from one still (frames briefs and commands):

| `twinkle`: rain-drop sparkle | `glint` along a blade | `pulse` + `brighten`: a lamp | `sparks` with a floor bounce |
|:---:|:---:|:---:|:---:|
| ![rain-drop sparkle](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/twinkle.gif) | ![glint along a blade](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/glint.gif) | ![a lamp](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/lamp-glow.gif) | ![sparks with a floor bounce](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/sparks.gif) |

| `puffs`: chimney smoke | `cycle`: lava on its ramp | `bend`: a banner sways | `arc`: electricity |
|:---:|:---:|:---:|:---:|
| ![chimney smoke](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/puffs.gif) | ![lava on its ramp](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/lava-cycle.gif) | ![a banner sways](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/banner-bend.gif) | ![electricity](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/arc.gif) |

| `flash`: hit flash | `palette` and `swap` | `parallax` loop | `rain` over a scene |
|:---:|:---:|:---:|:---:|
| ![hit flash](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/hit-flash.gif) | ![palette and swap](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/palette-swaps.gif) | ![parallax loop](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/parallax.gif) | ![rain over a scene](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/rain.gif) |

| `snow`: seen only in the lamp light |
|:---:|
| ![snow under a lamp](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/snow.gif) |
| `pxw.py snow out --bg street.png --light 43,8,40,40,8` ([recipe](https://github.com/m4bwav/pixelwright/wiki/Recipes#snow-that-only-shows-in-the-light)) |

Scene loops new in 1.37 to 1.39, 24 frames at 20 fps ([Effects catalog](https://github.com/m4bwav/pixelwright/wiki/Effects-Catalog#32-a-moon-turns), sections 32 to 46):

| `spin`: a moon turns | `flow`: light in a crystal | `foam`: rapids round rocks | `bolt`: lightning |
|:---:|:---:|:---:|:---:|
| ![a moon turns](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/moon-spin.gif) | ![light in a crystal](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/crystal-flow.gif) | ![rapids round rocks](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/rapids-foam.gif) | ![lightning](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/lightning.gif) |

| `glint` scan + `mirror` | `relight`: day to night | `billow`: a bent plume | `sway`: wind in wheat |
|:---:|:---:|:---:|:---:|
| ![glint` scan + `mirror](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/scan-reflect.gif) | ![day to night](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/day-to-night.gif) | ![a bent plume](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/smoke-billow.gif) | ![wind in wheat](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/wheat-sway.gif) |

| `dissolve` and back | `stipple`: a spirit of dots | `bokeh` in a forest | `wipe`: block transition |
|:---:|:---:|:---:|:---:|
| ![dissolve` and back](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/dissolve.gif) | ![a spirit of dots](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/stipple-spirit.gif) | ![bokeh` in a forest](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/bokeh.gif) | ![block transition](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/block-wipe.gif) |

| `neonrain`: neon city in the rain (1.39) |
|:---:|
| ![neon rain into a mirrored pool](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/effects/neon-rain.gif) |
| `pxw.py neonrain out --bg city.png --floor 34` ([catalog](https://github.com/m4bwav/pixelwright/wiki/Effects-Catalog#46-neon-rain-into-a-mirrored-pool)) |

## Teach it in a card

`pxw.py tutorial` turns a JSON spec into an animated tutorial card like the one below, for a README or wiki page.
See [Tutorial cards](https://github.com/m4bwav/pixelwright/wiki/Tutorial-Cards).

![One still, three animations](https://raw.githubusercontent.com/wiki/m4bwav/pixelwright/images/tutorials/one-still-three-animations.gif)

## Commands by job

`pxw.py` has 92 commands; each prints one JSON object and exits 1 when a gate fails. The main ones are below, and
the wiki has the [full list](https://github.com/m4bwav/pixelwright/wiki/Command-List).

| Job | Commands |
|---|---|
| Turn a render into pixel art | `make` (all steps from a recipe), `items` (one generated sheet of separate things to a sprite each), `snap`, `bg`, `palette`, `clean`, `crop`, `pixelize`, `tells`, `offgrid` (flags renders that are half vector art), `blocks` (block size, then whether it holds everywhere; `--expect WxH`, `--fix`), `holes` (see-through bites a background cut left in faces; `--source`, `--fill`), `halo` (old background left in a cut-out's edge; view and repair), `debris` and `islands` (backdrop between the legs, loose specks; `--fix`), `aa`, `lines`, `clusters` (line and pixel craft), `find` and `tech` (pixel art in a folder, and what techniques it uses) |
| Colour | `palette`, `palettes`, `swap`, `ramp`, `fit` (Game Boy and NES budgets; `--sprite`/`--scene` NES colour rules), `ladder` (one item at 16/24/32 px); `ramp --check` shape flags, `ramp --wheel` palette grids |
| Tiles and UI | `tile`, `tilecheck` (what shows when a tile repeats; the gate for a set), `tilevary` (variants that fit side by side), `tilelay` (a map without the grid), `hextile` (a hexagon tile from a texture, or the check of one), `tileset`, `cubenet` (fold a cross sheet into a block), `iso`, `isolines` (2:1 line rhythm), `isocircle`, `isoorder` (draw order of isometric boxes), `ysort` (sort rows of top-down props; `--split`), `nineslice`, `uikit` (a sheet of panels, buttons and icons cut by one template, so a new sheet is a new skin), `font`, `parallax` (pixel-perfect loop), `screen` (native resolution and tile fit) |
| Docs | `tutorial` (an animated tutorial card GIF from a JSON spec, for a README or wiki page) |
| Animate a still in code | `frames`, `grid`, `mask`, `buildup`, `assemble`, `collapse`, `breathe`, `idle-breathe`, `shine`, `glitch`, `rain`, `snow`, `neonrain` |
| Clean a model's animation | `anim`, `dirs`, `loop`, `loopcheck`, `gait`, `fxcheck`, `strike` (attack timing), `flash` (hit flash), `overlap`, `contact`, `motion` (where a strip moves, and boxes that must stay still), `cycle-mirror`, `loopplan`, `squash` |
| Check a cut-out rig | `intact` (no loose or doubled part), `rigid` (a hand moves as one piece), `limbcut` (no clothing cut with the arm), `legible` (the sheet against its floor) |
| Edit models and poses | `pad`, `unpad`, `locality`, `action-inputs` |
| 3D-ish | `rotate`, `stack`, `carve`, `normals` (`--materials`: maps for glow, roughness and metal), `shadow`, `reflect`, `rendersheet` (renders of a 3D model in every facing to one sheet; the same `--palette` keeps two versions of a model alike) |
| Aseprite | `aseprite` (frames or a strip to an `.aseprite` file with timings, tags and layers), `layers` (cut a sprite into parts, with what each part hides filled in), `touchup` (what a hand edit changed) |
| Ship it | `pack`, `atlas`, `review`, `doctor` |

Worked recipes for common jobs (a game-ready sprite from a render, a seamless tile, an idle loop, an engine atlas)
are on the wiki: [Recipes](https://github.com/m4bwav/pixelwright/wiki/Recipes).

## Aseprite

Hand a sprite to [Aseprite](https://www.aseprite.org/) for finishing, then let the agent learn from the edit:

```
python pxw.py aseprite walk.aseprite walk0.png walk1.png walk2.png walk3.png --duration 100,80,100,80 --tag walk:0-3
python pxw.py layers knight.png parts --part arm=arm.png       # parts as layers, hidden pixels filled in
python pxw.py touchup walk0.png edited.png --diff diff.png     # what did the person change?
```

`--sheet 16` takes one strip in place of separate frames, and `palette --gpl` writes the locked colours as a palette
file for Aseprite. pixelwright does not drive the editor itself; an Aseprite MCP server can, and the two meet at
the file. Details: [Aseprite](https://github.com/m4bwav/pixelwright/wiki/Aseprite) on the wiki.

## Skills

| Skill | Job |
|---|---|
| [pixelwright](skills/pixelwright/SKILL.md) | the hub: routes, and holds `scripts/pxw.py` |
| [pixelwright-make](skills/pixelwright-make/SKILL.md) | a render or drawing becomes real pixel art |
| [pixelwright-animate](skills/pixelwright-animate/SKILL.md) | an existing still moves; sheets, previews, review page |

Rendering a new still is a generator's job (ComfyUI, PixelLab); judging pixel art is artwright-pixel's. pixelwright
sits between them and does not rebuild either. Many small sprites from a seed, without art, go to
[procwright](https://github.com/m4bwav/procwright) when it is installed.

## Install

New to this? Start with [Getting started](https://github.com/m4bwav/pixelwright/wiki/Getting-Started).

Claude Code:

```
claude plugin marketplace add m4bwav/pixelwright
claude plugin install pixelwright@pixelwright
```

Google Antigravity: `agy plugin install https://github.com/m4bwav/pixelwright`.

Other agents (Copilot, Codex, Cursor, Gemini CLI): point them at the `skills/` folder. Python 3.9+ with numpy and
Pillow ([how to install](https://github.com/m4bwav/pixelwright/wiki/Install-Python)):

```
python -m pip install numpy pillow
python skills/pixelwright/scripts/pxw.py doctor
```

## Quick start

Make:

```
python pxw.py snap render.png snapped.png              # what grid is in this render?
python pxw.py make recipe.json out                     # snap, background, palette, clean, crop, gates
python pxw.py palette sprite.png q.png --palette pico-8 --gpl pico.gpl
python pxw.py tile grass.png grass-tile.png            # wrap the edges with no new colours
python pxw.py tilevary grass-tile.png family           # four variants with the same border
python pxw.py items sheet.png icons --sheet 4x4        # sixteen icons, one pixel size, one palette
```

A recipe:

```json
{"id": "potion", "input": "render.png", "palette": "from:chest.png,key.png",
 "clean": {"orphans": true, "outline": "selective"}, "crop": {"pad": 1, "size": "32x32"}}
```

Animate:

```
python pxw.py grid machine.png grid.png                # read coordinates off the still
python pxw.py mask brief.json mask.png                 # check the regions
python pxw.py frames brief.json out --root .           # sheets, previews, gates.json
python pxw.py review batch --port 8765                 # click page, picks.json
```

Recipe schema: [skills/pixelwright-make/references/recipe.md](skills/pixelwright-make/references/recipe.md).
Brief schema: [skills/pixelwright-animate/references/brief.md](skills/pixelwright-animate/references/brief.md).

## Coming from spritewright

Same briefs, same sheets, same gates files; the animation output is byte for byte the same. The CLI is now
`skills/pixelwright/scripts/pxw.py`. `skills/pixelwright-animate/scripts/sw.py` still runs for one release and
calls `pxw.py`; `SPRITEWRIGHT_AW` is still read beside `PIXELWRIGHT_AW`. Uninstall the old plugin
(`claude plugin uninstall spritewright@<marketplace>`) and install pixelwright.

## Works with

Each of these plugins works on its own. Together:

- **[artwright](https://github.com/m4bwav/artwright)**: artwright's `aw.py` measures pixel art (grid, palette, doubled corners). pixelwright fixes what it finds, and still works on its own.
- **[polywright](https://github.com/m4bwav/polywright)**: `pw.py directions` renders a 3D model in 4, 8 or 16 facings with its shadow, part colours and normals, and `rendersheet` makes one pixel art sheet of it: one palette, one grid, one pivot.
- **[sfxwright](https://github.com/m4bwav/sfxwright)**: pixelwright makes no sound. With sfxwright installed, the actions that need sound go to it (`synth retro` suits pixel games and needs no model), and its `sounds.json` pairs files with strips.
- **[askwright](https://github.com/m4bwav/askwright)**: pixelwright's review page links to an askwright question set or inbox, so keep/redo picks and the questions that go with them sit together.
- **[grindwright](https://github.com/m4bwav/grindwright)**: grindwright's animation lane runs pixelwright and tracks each render's start and end images, so a changed input files a redo.
- **[fractalwright](https://github.com/m4bwav/fractalwright)**: fractalwright's renders become pixel-art fractals through pixelwright's grid snap and palette lock.

More on each pairing, with an example flow: [Works with](https://github.com/m4bwav/pixelwright/wiki/Works-with) on the wiki.

## Choices made

Built-in palettes: PICO-8 (CC0) and the four Game Boy greens; every other palette comes from a file, since Lospec palettes carry their own
licences. Dithering is ordered (Bayer) only and off by default; `"space": "linear"` keeps each area's light. Grid detection is pixelwright's own (phase
coherence over edge positions, checked by a spectrum of the colour steps), so it works without artwright; artwright's checks are called, never copied.

## Development

`python tests/test_pxw.py` (animation), `python tests/test_make.py` (make), both offline with fixtures drawn in
code, and `python tests/check_skills.py`. CI runs them on Windows, macOS and Linux. Rules for agents:
[AGENTS.md](AGENTS.md).

## Maintenance

An evergreen unit: research in [RESEARCH.md](RESEARCH.md), changes in [CHANGELOG.md](CHANGELOG.md), lessons in
[LEARNINGS.md](LEARNINGS.md), test runs in [TESTS.md](TESTS.md), schedule in `evergreen.json`, procedure in
[MAINTENANCE.md](MAINTENANCE.md).

## License

MIT. See [LICENSE](LICENSE). Security: [SECURITY.md](SECURITY.md).
