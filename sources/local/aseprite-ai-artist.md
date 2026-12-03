# with-pebbly/aseprite-ai-artist (MIT): Aseprite MCP + pixel-art rule KB

- Link: https://github.com/with-pebbly/aseprite-ai-artist
- Targets: pixelwright,artwright
- Licence: MIT (LICENSE, Copyright (c) 2026 with-pebbly)
- Started: 2026-12-02

## Install and licence

- EULA: none; public GitHub repository under MIT, no reverse-engineering terms. Code not run (npm), only read.
- Report: none: a cloned public repo, not an installed product, so `hw.py local` does not apply.
- audited: hw.py audit on the clone; the two "injection" hits are a BOM-stripping regex in src/lib/grid.ts:199 and its test, false positives. No instruction text acted on.

## Routes used

- tier A: public MIT source read in scratch (README, rules/, docs/evals/benchmarks.md, skills/ and agents/ listings).

read: rules/92-generated-art-tells.md
read: docs/evals/benchmarks.md
read: rules/ (file list), skills/ (list), agents/ (list), src/lib/ (list), LICENSE
read: D:/m4bwa/Claude/Projects/Ai/pixelwright/skills/pixelwright/scripts/pxw.py (subcommand list, clean/orphans, detect_scale, review)
read: D:/m4bwa/Claude/Projects/Ai/artwright/skills/artwright-pixel/SKILL.md
read: D:/m4bwa/Claude/Projects/Ai/artwright/skills/artwright-pixel/references/pixel-art.md

## Techniques observed

- A catalogue of 33 "generated-art tells" in five groups (grid, colour, clusters, edges, process), each with a detect step and the smallest fix, plus thresholds for a <=32 px sprite: <=16 colours (<=32 at 64 px), 0 off-palette, 0 near-duplicate pairs (dE<3), 0 semi-transparent, 0 isolated pixels (one justified highlight), outline >=60% one colour.
- Rule "one tell proves nothing; three independent tells together mean machine-made or auto-resized"; report neutrally with counts.
- Run-length triage of one row: all runs a multiple of k>1 = pre-scaled (recoverable), runs spread with no common divisor = mixels (redraw, do not snap).
- Fix order: pitch/scale, palette, silhouette and light, clusters and banding, edges, details; rerun the detector after each fix and quote before/after counts.
- Tells their validator cannot see and leaves to the eye: X1 speckle (many same-colour clusters under 3 px), X4 equal detail everywhere (similar colour counts in every region, no quiet zone), S4 perfect mirror symmetry, C6 highlights on both sides.
- Benchmarks: three fixed multi-step briefs with written pass criteria, scored separately for compliance, quality and cost (tokens, wall time).

## What our targets do now

- artwright `aw.py pixel` already measures grid scale/offset, lattice alignment, uniform blocks, blend pixels, colour budget, near-duplicate pairs, palette match, orphans, jaggies, banding, corner doubles, pillow (with eight light directions), partial alpha, outline, tile seams, frame consistency. So most of the catalogue is covered.
- pixelwright `pxw.py` has `clean --orphans`, `detect_scale`/`snap`, `ramp` checks and `fxcheck`, but no image-level tell score.
- Not covered anywhere: X1 speckle (clusters of 2 px, beyond single orphans), X4 detail evenness, S4 exact mirror on a pixel sprite (`aw.py stats` has mirror_symmetry for paintings only), and a combined "how many independent tells" verdict.

## Verdict

adopt-partly: `pxw.py tells` built (pixelwright 0.34.1) as a report, not a gate. Tuning set 4 hand-placed sprites (aseprite-ai-artist docs/media PNGs at native scale) vs 19 AI renders (D:/ComfyUI/output/krea2_test pixel_/sprite_, snap then palette --colours 16): thresholds speckle_share>0.55, detail_cv<0.40, mirror_lr>=0.98; mean tells AI 1.05 vs hand 0.00, AUC 0.947. Per metric AUC: speckle_share 0.868, detail_cv 0.382 (inverted: AI tiles vary more), mirror_lr 0.434. Before: pxw.py had no image-level tell score. The held-out pair came out reversed (hand 1 tell, AI 0), so by the method the threshold verdict does not hold: keep the raw numbers as reported fields, never gate. Small hand set (5 in all); widen it before trusting any threshold. Raw output: aseprite-ai-artist-measure.txt.

built: D:/m4bwa/Claude/Projects/Ai/pixelwright/skills/pixelwright/scripts/pxw.py (tells_metrics, cmd_tells)
built: D:/m4bwa/Claude/Projects/Ai/pixelwright/tests/test_pxw.py (TellsTest)
built: D:/m4bwa/Claude/Projects/Ai/pixelwright/skills/pixelwright-make/SKILL.md (Step 3 line)
held-out: C:/Users/m4bwa/AppData/Local/Temp/claude/ede89821c2e8e5f6/296fc180-5af1-4801-9951-e497f38b0fb9/scratchpad/tune/hand/mascot.png (aseprite-ai-artist docs/media/mascot.png nearest /8 to 32x32): before n/a (no command), after tells 1 (speckle 0.5333, detail_cv 0.3865, mirror 0.791)
held-out: C:/Users/m4bwa/AppData/Local/Temp/claude/ede89821c2e8e5f6/296fc180-5af1-4801-9951-e497f38b0fb9/scratchpad/tune/aiq/pixel_2002_k8.png (D:/ComfyUI/output/krea2_test/pixel_2002_k8.png, pxw snap then palette --colours 16, 32x32): before n/a, after tells 0 (speckle 0.4884, detail_cv 0.4845, mirror 0.5781)

## Generalize

Generalize-ready: no. artwright could take speckle_share as a reported-never-failed field of `aw.py pixel` (the only metric with separation, AUC 0.868), but only after a larger hand-made set confirms it; detail_cv and mirror_lr did not separate.

## Script plan

script: pxw.py tells
- Command: `pxw.py tells <sprite.png> [--tile 8] [--json]`, written fresh, standard library only (reuse pxw.py's PNG reader).
- Inputs: a native-scale RGBA sprite (run `snap` first if scale > 1).
- Outputs (JSON): `speckle_share` (same-colour 4-connected opaque components of size 1-2 divided by all components), `detail_cv` (coefficient of variation of unique-colour count over opaque tiles; low = equal detail everywhere), `mirror_lr` (share of opaque pixels equal to their left-right mirror; 1.0 = exact mirror), and `tells` (count of flags: speckle_share above a threshold, detail_cv below one, mirror_lr >= 0.98), plus coordinates of the first speckles.
- Metric: separation between a hand-made set and an AI-generated-then-snapped set (mean tell count and AUC); set thresholds on the tuning set only.
- Held-out: keep one hand-made sprite and one snapped AI sprite from Mark's own outputs aside; record `held-out:` before/after tell counts.
- Test: a synthetic fixture (a checkerboard of 1 px specks gives speckle_share 1.0; a flipped-and-joined half gives mirror_lr 1.0).

independent: fresh agent reran origin/main `pxw.py tells` 2026-12-02; edge inputs sane (1x1 gives 2 tells = noise, symmetric hand art trips mirror); held-out hand mascot.png 1 tell (speckle 0.533), AI pixel_2002_k8.png 0 tells (speckle 0.488): no separation, reversed.
