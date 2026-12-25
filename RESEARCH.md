# Research: pixelwright (formerly spritewright)
<!-- harvestwright: xikhar-pixelcore https://github.com/xikhar/pixelcore tier - 2026-12-15 (R-20261215-1) -->
<!-- harvestwright: sg-breathe-recolor https://github.com/aldegad/sprite-gen/blob/main/docs/breathing.md tier - 2026-12-03 (recolor note R-20261203-1) -->

Findings that back [README.md](README.md). Changes they caused are logged in [CHANGELOG.md](CHANGELOG.md); procedural lessons live in [LEARNINGS.md](LEARNINGS.md); test runs and their evidence in [TESTS.md](TESTS.md); schedule and state in `evergreen.json`. Protocol: MAINTENANCE.md.

Topic: Making real pixel art from AI renders and drawings (true-grid snap, palette lock, background, outlines, crop, tiles, gates) and animating existing 2D game sprites with code-made effects inside region masks (palette-locked frames, exact gates, sheets, previews, click review); PixelLab and other AI tools as sources and fallbacks. Tier `moderate`. Last refresh 2026-10-23; next due 2026-11-22.

## Current understanding

- **Settled (high confidence):** for a sprite that already exists, animate a region, not the whole sprite. AI
  image and video models redraw every frame ("each frame is a new roll of the dice", R-P2), so the approach that
  ships is code-made effects inside a mask with the still as the rest frame. R-P4, R-P5 and R-F11 all converge
  on base plus overlay or patch. A 2026-10-23 pilot built 4 sheets for 2 buildings this way; all gates passed and
  the reviewer kept all 4.
- **No maintained tool does this job** (R-F1, R-F11 to R-F16): every popular sprite skill or MCP server makes
  motion with a paid model and gates nothing by pixel diff or palette. The nearest neighbours (SpriteCook skills,
  OpenAI's sprite-pipeline, claude-pxl) are pointed at, and their checks were borrowed (loop close, flicker look,
  frame-1 lock-back).
- **Gates are exact:** RGBA equality for the rest frame and outside the mask (perceptual diffs hide 1 px edge
  changes, R-T2), one palette across all frames (per-frame quantising flickers, R-P1), constant frame size and
  anchor (R-T5). No published harness exists for these (R-T9); this unit's tests are the harness.
- **Moving:** PixelLab's API (endpoints, size and frame limits, credit costs; spec version "dev", R-S2, R-S3) and
  the crowd of hosted sprite MCP servers (R-F1). Re-check both every refresh.
- **Thresholds are taste, not fact:** the "noticeable" floor (8% changed or +40 focal brightness) comes from one
  project's picks; no source gives numbers (R-T9). Calibrate per project from review notes.
- **Previews:** APNG through Pillow (lossless, per-frame durations); GIF bands many-colour stills and rounds
  timing to 10 ms (R-S7, R-P12).
- **Engines:** the sheet name `<id>-<anim>-<N>f.png` is the hand-off; Unity slices through
  `ISpriteEditorDataProvider` with stable sprite IDs (R-S8), Godot through `SpriteFrames` (R-S9). Import code
  stays in the project.

## Open questions

- Wandering grids: a grid bent like a warped photo (`snap` 36% exact, Pixel Art Fixer 100%) or drifting by more than a
  cell (both 7%); does a lattice of local pitches pay for its complexity? See R-20261224-1.
- Does PixelLab `animate-with-text-v3` take an arbitrary non-character image directly, or through `/uploads`
  first; does it accept a palette or mask? (schemas in `api.pixellab.ai/v2/openapi.json` not read in full)
- PixelLab USD price per generation and per-tier quotas (the pricing page renders by JavaScript; use a browser or
  fetchwright).
- Does Pillow 13 merge identical consecutive APNG frames (PR #7146 era behaviour)? The preview's hold frames
  depend on it; a one-line local test settles it.
- Build-up reveal order at small sizes: structural bottom-up (current) or another reveal; only a 2015 3D
  prerender case exists (R-P6).
- Saint11 timing and particle guidance was not reached; fetch saint11.art directly.

## Search plan

Four tracks; every refresh runs at least one query on each (scope each to the period since the last refresh; add
the year). Protocol §4 explains the tracks and how tooling, practice and testing findings are judged.

Subject:

- Pixel Snapper, unfake, proper-pixel-art releases and READMEs (what they now fix that pxw.py does not)
- `https://api.pixellab.ai/v2/llms.txt` (diff against the last refresh) and `openapi.json` (read with offsets)
- `pixellab.ai/docs/tools/animate-with-text-new`, `pixellab.ai/termsofservice` (clause 2.1, ownership)
- `aseprite.org/release-notes/` and `aseprite.org/docs/cli/`
- Pillow image-file-formats page (APNG, GIF) and `docs/releasenotes`
- Unity sprite data provider API (the 2022.2 manual page or package API docs; Unity 6 manual URLs redirect-loop);
  Godot `SpriteFrames` class page
- Official forums: PixelLab Discord (no public forum or changelog), community.aseprite.org,
  discussions.unity.com (2D category), forum.godotengine.org, github.com/python-pillow/Pillow/releases

Tooling:

- `https://registry.modelcontextprotocol.io/v0/servers?search=sprite` and `?search=pixel` (many new entries; note
  dates)
- `gh search code 'path:SKILL.md sprite animation'` and `'path:SKILL.md "pixel art"'` (needs auth)
- skills.sh repo pages for spritecook/skills, nousresearch hermes-agent pixel-art, omer-metin pixel-art-sprites
  (weekly installs)
- `raw.githubusercontent.com/openai/plugins/main/plugins/game-studio/skills/sprite-pipeline/SKILL.md`
- github.com/willibrandon/pixel-plugin, github.com/Hugo-Dz/spritefusion-pixel-snapper (archive flags, releases)
- Supersession sweep: `"sprite animation" skill deprecated OR superseded OR archived <year>`

Practice:

- forums.factorio.com `working_visualisations`; community.aseprite.org rotation and timing threads
- `"build-up animation" OR "construction animation" city builder pixel <year>`
- `site:itch.io devlog pixel art building animation <year>`; Reddit r/PixelArt, r/gamedev, r/aigamedev through
  fetchwright (WebFetch is blocked there)
- hn.algolia.com `search_by_date?query=pixel%20art%20animation`

Testing:

- `pixel art palette check OR lint OR validate CI <year>`; Glama pages of aseprite MCP servers (metric schemas)
- `sprite sheet visual regression OR snapshot test game <year>`
- `site:arxiv.org sprite animation evaluation OR benchmark <year>`

Best sources (primary first): PixelLab llms.txt and openapi.json, Aseprite release notes and CLI docs, Pillow
docs, Unity and Godot manuals, the MCP registry, skills.sh, forums.factorio.com, community.aseprite.org. Noisy:
SEO "best AI pixel art" lists, Kling and Pixa marketing pages, OnWorks mirrors, third-party PixelLab reviews.

## Findings log

Newest first. Sub-ids from the creation pass: R-S (subject), R-F (tooling), R-P (practice), R-T (testing).

### R-20261225-1 · 2026-12-25 · Factorio's sprites: 3D models rendered in layers
- summary: All objects are rendered from 3D models (19), in layers the engine assembles (146), shadows as outputs of their own, cropped sprites with a shift back to the centre (194). For team colours both the mask and the area under it are grey (218). About 7,680 frames of smooth asteroid rotation were replaced by normal maps and a shader (411). The posts name no camera angle, number of facings or downscaling rule, and none reduces colours: the palette and grid steps here are our own.
- sources: https://www.factorio.com/blog/post/fff-19 ; https://factorio.com/blog/post/fff-146 ; https://direct.factorio.com/blog/post/fff-194 ; https://factorio.com/blog/post/fff-218 ; https://factorio.com/blog/post/fff-411
- magnitude: 0.3
- applied: C-20261225-5

### R-20261224-1 · 2026-12-24 · Grid finders compared: pixel-bench and Pixel Art Fixer (Retro Diffusion, both MIT)
- Source: https://github.com/Retro-Diffusion/pixel-bench (43 kinds of damage with known answers) and
  https://github.com/Retro-Diffusion/pixel-art-fixer; read and run 2026-12-24, no code taken.
- On 1,204 inputs from 28 images nobody tuned on, exact native size: `snap` of 1.45 27.0%, Pixel Art Fixer 88.1%, `snap`
  of 1.46 85.4%. On an earlier 1,720: Pixel Snapper 3.6%, unfake 4.1%.
- Adopted in 1.46.0 (C-20261224-6): a second detector, written fresh from the idea that a smooth enlargement still has
  kinks in its slope. Answers the open question which fixer fails least.
- Numbers and what was dropped: ai-docs/notes/2026-12-24-grid-finders-measured.md.

### R-20261222-2 · 2026-12-22 · Google's image guide: transparent PNGs from a model carry stray alpha (technique harvest)
- Summary: Google's guide for Nano Banana 3, its first image model with a real alpha channel, says empty areas can hold alpha 1 to 5, so boxes and sheet slices should count alpha under 16 as empty, and that an RGBA file may be opaque all over. `pxw.py crop` took any alpha above 0 as sprite, so two such pixels grew a 16x21 sprite's box to 59x59. The default output is unchanged; the result now names the fault and `--floor 16` clears it.
- Track: practice
- Sources: https://aistudio.google.com/docs/image-generation (Prompting tips for alpha transparency, read 2026-12-22)
- Magnitude: 0.1
- Applied: `pxw.py crop --floor`, recipe `crop.floor`, transparent-assets.md, recipe.md

### R-20261222-1 · 2026-12-22 · Matthieu Rappeneau (Rappenem), pixel art tutorial cards (technique harvest)

- Source: artstation.com/rappenem, read through its public feed (224 posts, 480 pictures; 25 tutorial titles, 2024 to
  2025). All rights reserved: method only.
- Finding: the still cards share one shading order, and three of its steps were nowhere in this plugin (dark inner lines
  removed, the darkest band inside the shadow, a second light from the far side). Measured on the sphere card, greys from
  the light to the far rim: 176, then 98, then 164. Gold keeps warm, strongly coloured lights, against the steel
  convention in `ramp --check --material metal`.
- Response: `pixelwright-make/references/materials.md`. The order is the artist's practice, not a tested result; in one
  drawn 32 px sphere, an independent check saw most of the gain come from choosing a light side. Where the cards differ
  from this plugin's rules (steel's darks, inner lines, outline, white on glass), the rule stays and the card is a variant.
- Not covered: the feed shows animated posts as one still, so the artist's effect animations were not studied.

### R-20261218-1 · 2026-12-18 · Quiet check: Aseprite 1.3.18.7 patch; sprite MCP field unchanged
- Summary: Aseprite v1.3.18.7 (2026-12-15) fixes Gradient and Text tools on cels with negative origin and a Lua stack leak; CLI sheet export unchanged. PixelLab: no dated API change found since the last check (v2 llms.txt still lists the (new) 8-rotation and map tools). Tooling: SpriteCook, PixelForge, Retro Diffusion and pixel-plugin MCP servers are already noted; nothing new adopted. Practice and testing: nothing new.
- Track: subject (others quiet)
- Sources: https://www.aseprite.org/release-notes, https://api.pixellab.ai/v2/llms.txt
- Magnitude: 0.1
- Applied: none (note)

### R-20261214-1 · 2026-12-14 · Learning rules from the human's hand edit (r/ClaudeGameDev 1yj8lh0, technique harvest)
- Source: a solo developer's post on a Unity pixel-art game made with Claude Code (r/ClaudeGameDev, 2026-12) and
  its 13 comments; field report, no numbers. Pipeline: lore and pixel-art rules docs read on every art prompt; a
  render from Retro Diffusion (detailed but dirty colours); PixelLab edits from a written fault list, several rounds;
  code fixes (centre, mirror for the light side, background, stray pixels); an Aseprite MCP pass; the human's own
  final edit; then the agent studies the human's changes, they discuss why, and the agent writes the lesson into the
  rules doc.
- pixelwright already had every step but the last: snap, bg, clean (orphans, light side), crop anchors, the
  Aseprite route, pad/unpad and locality for model edits. Nothing read a human's edit back as rules.
- Adopted (C-20261215-33): `pxw.py touchup` (mirror and shift alignment, removed/added/recoloured, colour swaps,
  orphans cleared, rim share, regions, hints) and the five-step loop in make's recipe.md. Measured on code-drawn
  planted edits: 28 of 28 facts named, `locality` none (harvest notes 1yj8lh0).
- Also from the thread: models do big images well and small props badly (the author redraws all but the shape),
  and a smoothly shrunk drag icon broke the world's pixel size (already a shared rule: one pixel density).
### R-20261215-1 · 2026-12-15 · xikhar/pixelcore (MIT): what a palette snap does to hue (technique harvest)
- Source: github.com/xikhar/pixelcore, an agent skill with a WebGL2 light engine that snaps every lit frame to a
  palette; its checks reference and measure module compare the frame before the snap with the frame after it.
- Finding: a mean colour distance hides a lost hue. pixelcore names each connected area whose hue moves 30 degrees
  or more at the snap (both colours coloured, chroma 0.03+; or one near grey and 0.07 apart), from 30 px at a 360
  px shorter side, and warns that a palette with no near-black lifts the darks while the mean stays low.
  Measured here: a warm lamp pool on a cool wall snapped to a cool 8-colour palette scored mean 3.9 (about 2 is
  just visible) with one 885 px area gone blue-grey; with four warm colours added, no area. On a generated desert
  scene, PICO-8 turned a 3278 px peach sky grey and arch shadows purple (130 areas, darks crushed from L 13.3 to
  0); its own 24 median-cut colours moved 10 small areas (largest 17 px, an olive saddle cloth turned orange).
- Adopted in C-20261215-34: `shift` in `palette` and make's palette step, `palette --hue-gate`, recipe `hue_gate`.
- Not adopted: the engine itself (pixelwright makes pixels from renders and stills, not from a light engine),
  the ring count round a known lamp (needs the lamp's position; `aa` already flags concentric bands), the rigid
  background check (pixelwright's `parallax` loops are rigid by construction), loop seam and cadence (covered by
  `loopcheck`, `cadence_uneven`).

### R-20261203-1 · 2026-12-03 · aldegad/sprite-gen (Apache-2.0): keying, grid pitch, loop repair, idle breath, recolor (technique harvest)
- Source: github.com/aldegad/sprite-gen docs (chroma-alpha, pixel-unfake, loop-repair, breathing, recolor);
  ideas re-described in the harvest notes (technique-harvest ai-docs/sources/game/sg-*.md), code written fresh.
- Adopted in 0.39.0 (C-20261203-1): `bg --key measured|auto`, `snap --pitch-fallback runlen`, `loopcheck` and the
  fxcheck seam-over-median gate, the find-loop velocity term, `idle-breathe`.
- Recolor, note only: sprite-gen bakes palette-swap variants (exact RGB match, alpha kept, opt-in Chebyshev
  tolerance) from one spec holding several named variants, and drafts a map from a sheet's colours ordered by
  pixel count then hex. `pxw.py swap` already bakes exact matches and is stricter (it refuses unmapped colours).
  Worth adding later if asked: several named variants in one call, and a frequency-ordered map draft.
- Not adopted: RIFE in-between repair (needs a model; drop or regenerate the frame), 32-colour palette decontam,
  smooth (non-pixel) breathing, the windowed edge-alignment pitch score (disagreed between axes on a real panel).

### R-20261119-1 · 2026-11-19 · Pixel-art editor techniques from Aseprite and Pixelorama (technique harvest pa20)
- Sources: Pixelorama (github.com/Orama-Interactive/Pixelorama, MIT: rotation shaders, GradientMap shader,
  Palette.gd sort, onion skin), Aseprite (github.com/aseprite/aseprite: the MIT-licensed parts only, src/render
  error_diffusion and rotation, docs/ase-file-specs.md for frameTags direction and repeat; the editor's EULA parts
  gave ideas only), Piskel (onion-skin colours). Every line in pxw.py is written fresh; nothing copied from GPL code.
- Measured on drawn fixtures (technique-harvest ai-docs/tests/pa20): RotSprite at 30 degrees left 2 orphan pixels
  against nearest's 6; Floyd-Steinberg on a 4-colour grey ramp gave mean tonal error 6.4 against Bayer4's 13.3 and
  fewer orphans, but an irregular, frame-unstable pattern (stills only). A 64-cell map from 6 tiles with random
  flips dedupes to 24 tiles without flips, 6 with. A standard JASC .pal crashed load_palette (header read as hex).
- Adopted in 0.23.0 (C-20261119-1). Not adopted this round: octree quantise, cleanEdge, OmniScale, smear rotxel,
  HSV posterize, C-array export, .ase reader, iso/hex masks.

### R-20261025-1 · 2026-10-25 · Six books: three on pixel art, image processing, two on rendering
- Track: subject and practice. Magnitude 0.3 (bugs fixed, new opt-in steps; no claim reversed).
- Azzi, Pixel Logic: the most exact of the pixel books: staircase and anti-aliasing amounts, banding, outlines by
  background, hue-shifted ramps, dither only between low-contrast neighbours and never on animated parts (pp.
  111-120), popping rows of 2-3 px, faces kept out of sub-pixel motion, 3-frame minimum loops. Silber, Pixel Art
  for Game Developers: tile repetition faults, palette swaps, pixel flashing (confirms R-P10), flipped light.
  Dawe and Humphries, Make Your Own Pixel Art: fog at about 40% and 80% for middle and far layers, effect beats.
- Gonzalez and Woods, Digital Image Processing 4e: a peak counts only when it stands above chance (section 4.5 and
  the spectral chapters; the grid test, L-061); hole filling by region labelling (section 9.5).
- Hughes et al., Computer Graphics: Principles and Practice 3e: an ordered pattern is seen as its average light,
  so dither belongs in linear light (sections 17.4.5, 28.12); a box filter does not ring where Lanczos does
  (section 19); detail under 2 px aliases (section 25.4). Gambetta, Computer Graphics from Scratch: one pixel per
  major-axis step, and line and fill from one computation.
- Probes on 0.7.3: Bayer dither turned mid grey 75% white on black and white (a light-keeping mix is about 22%);
  Lanczos left a dark halo outside a bright disc reduced 8x; `fx_arc` bolts are about 30% redundant L-corners and
  `fx_scroll` at period 8 over 6 frames steps 1, 2, 1, 1, 2 (both for the animate pass).
- Notes, with page citations and the full proposal lists: kept with the owner's book-learnings records, outside
  this repository.

### R-20261113-1 · 2026-11-13 · AnyPose LoRA on Qwen-Image-Edit-2511 for mannequin poses (technique harvest)
- Source: r/StableDiffusion 1pw1s08; AnyPose base + helper LoRAs (Apache-2.0), 2511 Lightning LoRA (lightx2v,
  Apache-2.0), Qwen-Image-Edit-2511 fp8mixed (Apache-2.0).
- GPU test 2026-11-12d (technique-harvest tests/1pw1s08), 3 characters x 3 poses, 4 steps: pose error 0.240 (6/9
  scored) with AnyPose 0.7/0.7 vs 0.235 (5/9) plain; bleed 2/9 vs 1/9; 43.3 vs 38.6 s per image; same peak VRAM.
  Plain turned character a into pixel art 3/3, AnyPose kept her a photo. Verdict adopt-partly: plain 2511 is the
  default, AnyPose the fix when the style slips.

### R-20261112-2 · 2026-11-12 · Ref2FontV3 font atlas on FLUX.2 Klein 9B (technique harvest)
- Source: r/StableDiffusion 1qw83f5 (2026-02-05); SnJake/Ref2Font (MIT). Base FLUX.2 Klein 9B: non-commercial
  licence, so never in sold projects.
- GPU test 2026-11-12b (technique-harvest tests/k9): distilled 9B fp8, 4 steps, 3 "Aa" refs; wrong or missing of
  70: serif ~10, display ~12, pixel ~25 (skipped letters and duplicates, not malformed shapes); LoRA 0 gives
  gibberish. Verdict adopt-partly: draft atlas, then fill gaps. Own `pxw.py font` replaces their pipeline script.

### R-20261112-1 · 2026-11-12 · Klein 4B spritesheet LoRA for 2x2 four-view sheets (technique harvest)
- Source: r/FluxAI 1qzbz0f (2026-02-08, links an X post); model fal/flux-2-klein-4b-spritesheet-lora on Hugging
  Face, Apache-2.0 (commercial use fine; the FLUX.2 Klein 4B base is Apache-2.0 too). Related, not adopted:
  Mystic07/flux-lora-spritesheet (Klein 9B base, non-commercial: never in sellable projects).
- GPU test 2026-11-12 (technique-harvest tests/gpu1111/t_1qzbz0f.py): 6 subjects, Klein 4B distilled 4 steps,
  LoRA at 1.1 vs none. Clean 2x2 grid 5/6 vs 3/6 (base often draws 6-8 figures); four distinct views 3/6 vs 2/6
  (the LoRA repeats the back view on 2); identity held in all 12; 8.6 s vs 12.0 s per sheet, peak 15.5 GB.
- Taken: the route in pixelwright-make "Hand-offs" and `dirs --grid 2x2` with a repeated-silhouette flag;
  distinct views stay a human check.

### R-20261117-1 · 2026-11-17 · Code-drawn cost baseline and a skeletal-sprite route (technique harvest)
- Source 1: r/aigamedev 1xso9c4 (u/HugoDzz, https://www.reddit.com/r/aigamedev/comments/1xso9c4/, author's own
  numbers, n=6): Fable 5.2 at xhigh drawing sprites pixel by pixel took 3.5-6 min and 20.8k-33.8k output tokens
  per sprite, about $1.55 each at API price (~$9.30 for six); quality "not bad but not pro-grade". ComfyUI plus
  snap takes seconds and no API tokens, so code-drawn stays for tiny or edit-in-place sprites. Baseline for the
  queued LLM-paint vs ComfyUI+snap test (add token and time columns).
- Source 2: github.com/enoch3712/spine-hero-skill (r/aigamedev 1xtqr8f; no licence, README read, nothing run): one
  painting cut onto a Spine rig, the coding model writes keys and IK per move, an image model paints hidden parts
  and gear, a deterministic gate checks foot slide, ground speed, cracks, return to rest and drawing outside the
  box. Noted as the skeletal-sprite route for a character game with gear swaps (Spine is paid, rig scripts
  missing). Nothing taken; re-implement only the foot-slide and return-to-rest gate idea if pixelwright gets a
  character route.

### R-20261111-2 · 2026-11-11 · Edit-model border canvas and eight-direction ring sheets (technique harvest)
- Source 1: r/aigamedev 1pa9ygr (idea only): an edit model keeps a sprite's grid better when the sprite goes in
  at an integer scale on a solid border and comes back out of the same box. On FLUX.2 Klein 4B edits of six
  sprites, colour match was 0.898 against 0.874 for a plain stretch, so the gain is small; `pad`/`unpad` ship for
  the exact box and scale.
- Source 2: r/aigamedev 1tlidho (u/Chologism, idea only, prompt rewritten): eight facings in a 3x3 ring with an
  empty centre. Klein 4B passed the slicing gate 4/18 with correct rows on all four; Z-Image Turbo passed 7/18 but
  often faced the wrong way. Taken: `dirs` (slice + gate) and the prompt; facing stays a human check.

### R-20261111-1 · 2026-11-11 · Console budgets for retro sprites (technique harvest)
- Source: r/aigamedev 1q4pgaa, SpriteSwap Studio (idea only, no code taken): AI sprites made to fit real console
  limits. Taken: `pxw.py fit` (gb: 256 unique 8x8 tiles, 4 colours per tile, 4 shades in all; nes: 4 colours per
  16x16 attribute area; `--flip` counts mirrored tiles once) and a 4-shade `gameboy` palette for `palette`.

### R-20261110-1 · 2026-11-10 · Model sprite sheets and OKLCH ramps (technique harvest)
- Source 1: r/aigamedev 1wbmvnm (u/Practical_Low29): one line, "arrange it 4x4", gave a 16-frame combat sheet.
  Taken: the sheet prompt in model-effects.md and `pxw.py anim --sheet RxC`. Measured on a 4x4 sheet built from
  a real model pixel-art render (grid 7, cells jittered +-10 px, odd rows 30 px offset): gutter cuts clipped 0 of
  16 figures vs 10 for the equal split (2 vs 0 with no row offset); colours 20 vs 21; pinned foot-x mean step 0.05
  vs 0.5 px (offset sheet), 0.28 vs 0.17 px (aligned sheet). Neither had a grid shared across cells.
- Source 2: github.com/idlerunner00/procedural-pixel-creatures (MIT; r/aigamedev 1wv6slq): material ramps built in
  OKLCH with fixed lightness steps, lights hue-shifted toward ~92 (yellow) and shadows toward ~285 (blue-violet).
  Not taken yet: a possible `pxw.py ramp`, to be built only with a test of ramp vs extracted palette on
  artwright's pixel gate (backlog).

### R-20261109-4 · 2026-11-09 · Explosion and impact technique (user request, Godot step-4 screenshot)
- Sources: gamineai.com/blog/pixel-art-combat-fx-hitstop-smear-frames-impact-timing-2026 (2026-04-09: flash 1-2
  frames, explosion shake 10-16 frames, hit-stop 2-4 / 6-10 game frames, 3-8 debris pixels, sound transient on the
  hit-stop frame); an r/PixelArtTutorials explosion breakdown (2024-12, post 1hkuqv1: big and small explosion,
  big and small smoke with emitters as separate layers; thread itself 403 to fetch, read from the search summary);
  the user's screenshot (sheet at 80 ms, + flash 40%, shake, rocks, scorch, embers, smoke hold 1.8 s, light).
  The everscout game-design beat had nothing on pixel effects (recall 2026-11-09).
- Taken: an explosion pattern in effects.md and an engine game-feel bullet in timing-and-gates.md. Blog numbers
  are one vendor's guidance, not measured; treat them as starting values. Smoke-by-holes and colours retreating
  to the centre are standard pixel-art practice, not from these sources. No code change.

### R-20261109-3 · 2026-11-09 · Code-drawn pixel art (claude-pxl fork, r/aigamedev 1xb3k2l)
- Source: github.com/augusto-scarvalho/claude-pxl (fork of crsolver/claude-pxl, MIT), state of 2026-10-27: a JS
  DSL (palettes, ramps, grid strings, mirrors, layers, anims) with 14 commands and 404 tests; Node 22.18.
- Cost (author's own measurement): one agent drew a 320x180 animated street in 85 turns / 31 min; a planner plus
  forks pipeline cost about 5x the tokens and 2x the time and was less coherent.
- Taken: a code-drawn route row in the hub and six craft rules in pixelwright-make Step 4, credited. No code
  copied; the route is untested here (proposed test: same 32 px potion drawn vs rendered, scored by `aw.py pixel`).

### R-20261109-2 · 2026-11-09 · Normal maps from one sprite (r/aigamedev 1x9xg1c, Hugo-Dz)
- Source: github.com/Hugo-Dz/spritefusion-sprite-normals (Rust CLI and wasm, MIT), `src/relief.rs`. Credit: the
  method and default constants (shape 1.15, detail 6, blur 0.7 x 0.6 px + 0.3 x 1.2 px, strength 1.5) are theirs.
- Method: height = log-compressed distance to the silhouette edge plus the painted lightness, centred and blurred
  alpha-weighted at two scales; Sobel slope to a normal; flat (128,128,255) and the source alpha outside. A
  heuristic: dark paint reads as a recess.
- Taken into `pxw.py normals` in numpy only (an octagonal erosion distance instead of scipy's EDT). Their binary
  was not run. Measured: a 32 px mushroom mean normal z 0.574, two 96 px rubble stills 0.851 and 0.779, a 30-cell
  96 px collapse sheet 0.831 in 0.44 s; the relit strips read as volume lit from the upper left.

### R-20261109-1 · 2026-11-09 · ChatGPT GIF effects to game pixel art (r/aigamedev, kasperzackgames)
- Source: reddit.com/r/aigamedev/comments/1xrpexe (2026-11-09) and github.com/kasperzackgames/chatgpt-pixel-effects (MIT, d25ce12). Its clean_gif.py run here reproduces its README numbers and sheet byte for byte.
- Prompt rules: flat #FF00FF key (#00FF00 for violet), pin the effect to one ground point, ask for 2 to 3 px art pixels, keep tips under ~85% height. ChatGPT ignores size (~300x300, ~95k px) and draws pixels 2.5 to 4 px wide off-grid; 5 of 7 GIFs usable.
- Cleanup: key + edge despill, one fixed grid (or content-aware downscale via `unfake` when none), modal colour per cell, one OKLab k-means palette with an accent guard, greys detinted, x-pin to the ground. Taken into `pxw.py anim` without the scipy/scikit-learn/unfake deps (L-090).
- Extras not taken: relit background copy blended near the blast (fixed scenes only; engine lights with normal maps for blasts anywhere, per the thread); Godot hit feel (game-juice covers it).

### R-20261024-1 · 2026-10-24 · Survey for pixel creation (the pixelwright expansion)
- Track: tooling and subject. Magnitude 0.3 (scope widened; no animation claim changed).
- Fixers exist and are good at their core job: Sprite Fusion Pixel Snapper (Rust CLI and WebAssembly, MIT; grid
  snap and palette quantise), unfake (Rust, JS and a PyPI port; scale detection, Wu quantise, several downscale
  modes), proper-pixel-art (PyPI, MIT; one grid and palette over animation frames; PyAV bundles a GPL FFmpeg).
  None locks a sprite to an existing set's colours, cleans outlines or gates its output for an agent, and each is a
  heavier install than numpy and Pillow or not Python. Sources: artwright's pixel-art.md (checked 2026-10-21),
  pypi.org/project/unfake, help.scenario.com Pixel Snapper article.
- Aseprite CLI converts with `--color-mode indexed --palette x.gpl --dithering-algorithm ordered
  --dithering-matrix bayer4x4` and `--scale`; it is the user's own paid editor, so pixelwright writes `.gpl` files
  it reads instead of driving it. Source: aseprite.org/docs/cli.
- PixelLab (REST v2) generates with style references and does inpainting and animation: a source of renders, like
  ComfyUI. Its exact v2 routes were not confirmed this pass (llms-full.txt not read). Source: pixellab.ai/llms-full.txt
  listing, pixellab-mcp README.
- Decision: pixelwright's own snap (phase coherence over edge positions, block mode) plus palette, clean, crop and
  tile steps, gated by artwright's `aw.py pixel`; the fixers are named as alternatives.

### R-20261023-1 · 2026-10-23 · Creation pass
- Summary: two research agents covered all four tracks. Nothing maintained animates an existing still with
  masked code effects and pixel gates; the unit fills that gap and points at model-based tools as fallbacks. The
  pilot's design (mask, palette lock, rest frame = still) matches every practice source found. Cost: searches 40
  · fetches 45 · tool calls 87 · about 30 minutes of agent time.
- Track: subject, tooling, practice, testing
- Sources: below
- Magnitude: n/a (initial)
- Applied: C-20261023-1

#### Subject
- R-S2 · PixelLab v2: `animate-with-text-v3` (default; first_frame, action, frame_count; up to 256 px;
  w x h x frames <= 524,288), `interpolation-v2`, `edit-animation-v2`, `animate-pixminimax` (beta), `vfx`; Bearer
  auth, async jobs, `GET /balance`. https://api.pixellab.ai/v2/llms.txt
- R-S3 · "Animate with Text (New)" keeps the input as frame 1; 4 to 16 even frames; 64 px = 1 generation,
  128 px x 8 frames = 5. https://www.pixellab.ai/docs/tools/animate-with-text-new
- R-S4 · PixelLab ToS 2025-11-23: users own outputs, commercial use allowed, no training other models.
  https://www.pixellab.ai/termsofservice
- R-S6 · Aseprite v1.3.18.6 stable (2026-09-22); CLI `--sheet --sheet-type horizontal --data --format json-array`
  unchanged. https://aseprite.org/release-notes/
- R-S7 · Pillow writes APNG with per-frame duration, loop, disposal, blend; GIF is capped at 256 colours.
  https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html
- R-S8 · Unity sprite data provider API: factories, GetSpriteRects/SetSpriteRects, Apply, name-fileID pairs; keep
  spriteID stable. https://docs.unity3d.com/2022.2/Documentation/Manual/Sprite-data-provider-api.html
- R-S9 · Godot 4 SpriteFrames: sheet import, FPS per animation, per-frame duration multiplier.
  https://docs.godotengine.org/en/4.2/classes/class_spriteframes.html
- R-S10 · 8 to 12 fps convention, 12 the default, holds on twos (convention, no authority).
  https://polycount.com/discussion/comment/2323860

#### Tooling
- R-F1 · MCP registry: about 35 sprite or pixel servers, nearly all hosted credit generators added in the last 3
  months; none does masked local effects. https://registry.modelcontextprotocol.io/v0/servers?search=sprite
- R-F5 · The official PixelLab MCP covers characters and tilesets only and is all rights reserved; call REST for
  buildings. https://github.com/pixellab-code/pixellab-mcp
- R-F11 · spritecook-animate-assets (about 1.0K installs, MIT, no evals): model-based, paid; its per-frame
  checklist was borrowed. https://github.com/spritecook/skills
- R-F12 · OpenAI game-studio sprite-pipeline: seed frame, strip normalisation, frame-1 lock-back.
  https://raw.githubusercontent.com/openai/plugins/main/plugins/game-studio/skills/sprite-pipeline/SKILL.md
- R-F13 · willibrandon/pixel-plugin (387 stars): an Aseprite driver that exports Unity and Godot JSON; no gates.
  https://github.com/willibrandon/pixel-plugin
- R-F14 · Sprite Fusion Pixel Snapper (about 3.3k stars): grid snap and palette lock for cleaning renders.
  https://github.com/Hugo-Dz/spritefusion-pixel-snapper
- R-F15 · Procedural effect code exists only in pieces (hermes-agent pixel-art, gb-sprite); none is masked.
  https://skills.sh/nousresearch/hermes-agent/pixel-art

#### Practice
- R-P1 · Lock one palette across all frames; per-frame quantising flickers.
  https://chronocrash.com/forum/goto/post?id=111189
- R-P2 · AI frames are a new draw each time; keep only the masked region. https://kling.ai/topics/animate-pixel-art-ai
- R-P4 · Frames as patches over a base sprite, reviewed at zoom with a grid (claude-pxl, about 218 stars).
  https://github.com/crsolver/claude-pxl/wiki
- R-P5 · Factorio: animated parts as an overlay over an always-drawn base.
  https://forums.factorio.com/viewtopic.php?p=540609
- R-P6 · City-builder build-up: about 5 frames, ground plan to finished, following the structure.
  https://gamedeveloper.com/design/city-builder-games-make-build-up-animations-cheaply
- R-P7 · The first build frame must replace everything shown before. https://bugs.launchpad.net/widelands/+bug/842960
- R-P8 · Never rotate pixel parts with interpolation; always rotate from the original.
  https://community.aseprite.org/t/rotating-is-causing-distortion-to-the-sprite-solved/4380
- R-P9 · Sub-pixel motion only on large, flat areas.
  https://tinywarriorgames.com/2019/01/04/game-development-pixel-art-sub-pixel-animation/
- R-P9a - LCD sub-pixel art lights the R, G and B stripes of a screen pixel as separate grey-level lights (3x horizontal
  resolution); it shows only on stripe LCDs at 1:1 under a macro lens, so it is out of scope for game sprites. Do not
  confuse it with sub-pixel motion (R-P9). https://www.reddit.com/comments/1ygi3vu/ (2026-12-12)
- R-P10 · 1 px features blink under animation (unconfirmed lead). https://itch.io/post/12910150
- R-P11 · Idle loops: 2 to 4 frames of 1 px moves, long holds; the seam must not pop.
  https://itch.io/blog/559673/pixel-art-idle-cycle-animation-tutorial
- R-P12 · Preview timing from PNG frames or the engine, never a GIF (10 ms rounding).
  https://community.aseprite.org/t/animated-gif-export-rounding-frame-durations/1181
- R-P13 · Particles for pixel art are hard-edged palette pixels with a short trail, not soft circles.
  https://kenney.nl/learn/drawing-particle-effect-sprites
- R-P14 · No dated case studies of agents animating building stills (baseline for the next refresh).
  https://hn.algolia.com/api/v1/search_by_date?query=pixel%20art%20animation&tags=story

#### Testing
- R-T1 · aseprite-mcp `compare_frames` returns changed count, percent and bbox: the same metric shape as these
  gates. https://glama.ai/mcp/servers/NosytLabs/aseprite-mcp/tools/compare_frames
- R-T2 · pixelmatch ignores anti-aliased-looking pixels by default; use exact equality on pixel art.
  https://github.com/mapbox/pixelmatch
- R-T4 · Deterministic engine snapshots (seeded particles, fixed time).
  https://bugnet.io/blog/how-to-use-visual-snapshot-testing-for-game-ui-regressions
- R-T5 · Jitter comes from frame size changes under a fixed anchor; add a loop-seam check.
  https://bugnet.io/blog/fix-pygame-sprite-animation-flicker-on-rect-change
- R-T7 · SSIM, PSNR and LPIPS miss vanished props; human review stays the last gate. https://arxiv.org/html/2412.03685v2
- R-T8 · After import, check filter, compression and PPU; compression shifts colours.
  https://discussions.unity.com/t/sprite-color-loss-changes-when-imported/666275
- R-T9 · No published harness for mask-confined or "noticeable" sprite gates; build own fixtures (baseline).
  https://glama.ai/mcp/servers/NosytLabs/aseprite-mcp/tools/compare_frames
