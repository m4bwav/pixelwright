# Learnings: pixelwright (formerly spritewright)

Procedural lessons for [README.md](README.md). Research findings live in [RESEARCH.md](RESEARCH.md); every change is logged in [CHANGELOG.md](CHANGELOG.md); test runs in [TESTS.md](TESTS.md); state in `evergreen.json`. Format and write-time gate: MAINTENANCE.md (LEARNINGS-FORMAT). Promoted and retired entries live in [LEARNINGS-ARCHIVE.md](LEARNINGS-ARCHIVE.md), each with its reason.

Write an entry the moment a real signal happens: a user correction, the same error twice, a discovered workaround, an environment fact, a stated preference, a failed test or a failure in use. Check existing entries first, by meaning (`evergreen.py search "<the lesson>" --kinds learnings` finds near-duplicates in every registered unit): add / update / retire / none. Trigger and Hypothesis are required. Promote after three confirmations; retire when harmful > helpful.

## Active

### L-116 · 2026-12-26 · `run-the-reported-case`: a better benchmark does not mean that the reported picture is fixed
- Trigger: on fresh drawings `snap` misread 0 to 5% of plain sprites instead of 16 to 22%. The flag frame that had opened the item still came back as 13 x 12.
- Hypothesis: the drawings of the benchmark were made from the description of the fault, and waved more than the real case. The measure averaged over two directions, which hides steps that all go one way.
- Rule: put the reported picture into the test first, and run it before the benchmark numbers are written down. When it fails while the benchmark passes, add its kind to the benchmark.
- Evidence: ai-docs/notes/2026-12-26-single-sprites-measured.md; `test_a_flag_that_hardly_waves`; the kind `ripple` in 2026-12-26-single-bench.py, 65% misread before.
- Scope: skill (any fix that is judged on drawn cases)
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-26

### L-115 · 2026-12-25 · `rerun-all-after-each-edit`: a late edit to a detector gets every benchmark again, not only its own
- Trigger: a small rule added after the held-out runs of `snap` 1.54.2 passed 223 tests, the wiki example and three benchmarks. The fourth, for single warped sprites, had fallen from 97% to 50%.
- Hypothesis: the edit was judged on the pictures it was made for. A helper that found repeats also found them in any large flat shape, which no sheet shows.
- Rule: freeze the file, run every benchmark in ai-docs/notes that calls the command, and only then write numbers down. After any further edit start again; compare the released file with the frozen one (`cmp`). Test a new helper alone on pictures where it has to find nothing.
- Evidence: ai-docs/notes/2026-12-25-sheets-measured.md, "Two mistakes on the way"; `test_one_copy` fails on the faulty version.
- Scope: skill (pxw.py snap and its benchmarks)
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-25

### L-114 · 2026-12-25 · `run-covered-by`: "another tool already does this" is a claim to run, not to read
- Trigger: identical takes of a browser scene were to be ruled "covered", because a sibling's skill text said frame-exact. Two takes of a page with a CSS animation and a `setInterval` had 0 of 30 equal frames. The first comparison even said "identical": both folders were empty.
- Hypothesis: the text is true for the cases its author had, and a comparison of nothing with nothing passes.
- Rule: before an idea is ruled covered, run the other tool on the case that would break it, and count the files before comparing them. Then check one position against its true time: two equal takes can both be wrong (threewright 1.48.0 was).
- Evidence: threewright 1.48.0 and 1.48.1, `R-20261225-1` there; ai-docs/notes/2026-12-25-other-plugins-measured.md.
- Scope: skill (work queues and harvests)
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-25

### L-113 · 2026-12-25 · `stack-then-reparent`: start the next release on top of the open one and re-parent it after the squash
- Trigger: the six CI jobs take 8 to 10 minutes and the local suites as long. Seven releases in a day would have waited hours, and a squash merge leaves a stacked branch with commits that conflict.
- Rule: branch the next item off the open one. After the merge check that `git rev-parse origin/main^{tree}` equals the base branch's tree, then `C=$(git commit-tree "next^{tree}" -p origin/main -m "...")` and `git push origin $C:refs/heads/next`. No checkout is needed, so suites can keep running in the worktree.
- Evidence: pull requests 214 to 217, no conflict; the trees were equal each time.
- Scope: skill (releases of this repository)
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-25

### L-112 · 2026-12-25 · `hue-before-light`: match render colours by hue, and judge the worst image, not the mean
- Trigger: a grey antenna vanished in two of eight facings while every gate passed. Its pixels were there, in hull green.
- Hypothesis: the nearest colour by luma-weighted RGB hardly sees hue, so a dark grey takes a dark green of its own brightness. The mean error over all facings hid it (0.04, as good as a clean sheet).
- Rule: match in OKLab with hue counted twice (at 1.5 one pixel still went green) and gate the worst single image per part: 0.107 where it was broken, 0.073 at most where it was right.
- Evidence: `_hue_space`, `part_colour_error`, `PART_COLOUR_OFF` in pxw.py; tests RenderSheet. One model, so the limit is a warning and not a failure.
- Scope: skill (pxw.py rendersheet; `pixelize` still matches the old way)
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-25

### L-111 · 2026-12-24 · `example-before-merge`: write a new command's public example before its pull request merges
- Trigger: `halo --fix` exited 0 with 41% of the old rim still in the edge. Its tests, ten planted faults and CI on six systems had passed, and 1.44.0 was out; the wiki example showed it the same evening, on its first run. Again on 2026-12-25: `snap` 1.46.0 to 1.48.0 went out before their example, whose plain mushroom came back as 6 x 6 cells.
- Hypothesis: the tests and the code came from one fixture and one idea of the fault. The example is drawn later, by other rules, and its whole JSON is read, not only the fields a test asserts.
- Rule: for a new command or a new detector, write the program behind its wiki recipe (fixtures drawn fresh, not taken from the tests) while the pull request is open, read the full output and the picture, and check that `ok`, the exit code and the numbers tell one story. After the release run the same program on the tagged files and compare. A benchmark does not replace this: draw a few plain shapes too, since pictures full of detail hide what fails on simple ones.
- Evidence: ai-docs/notes/2026-12-24-wiki-verify-recipes.py; fixed in 1.45.0. The same run showed that `halo` misses an even two-pixel rim and that `tilecheck` calls a seam on an almost flat tile that wraps. Second case: 2,924 benchmark images scored the same before and after the fix; 900 plain drawings went from 48% to 60% (ai-docs/notes/2026-12-24-grid-finders-measured.md).
- Scope: skill
- Status: active · helpful 2 · harmful 0 · last_confirmed 2026-12-25

### L-110 · 2026-12-21 · `every-gate-passed`: a new fault passes every gate, so look at the moved part yourself
- Trigger: in ten lessons between 2026-10-23 and 2026-12-13 the gates had passed or could not see the fault, and it was found in play or by looking at the frames: L-013, L-016, L-032, L-088, L-098, L-099, L-100, L-102, L-103, L-108 (all in the archive).
- Hypothesis: each gate was written from an earlier fault, so it measures that fault. A new rig, material or join breaks something nobody measured yet.
- Rule: before review, open the part that moved at 4x to 10x over a flat saturated colour, at both extremes of its travel, at its joins (hand, shoulder, feet, hub, rim) and where one strip hands over to the next. When a fault is reported, write the gate that fails the old output and passes the new one in the same change. Still missing: a gate that a lying figure rests on its body (the lowest tenth of the rows holds its widest run).
- Evidence: `rigid`, `limbcut`, `debris`, `islands` and `intact --ghost` were each built that way; on one project's 33 figures the first three failed 20, 21 and 29 of the old results and none of the new ones.
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-21

### L-106 · 2026-12-02 · `tells-on-probation`: `pxw.py tells` reports, it never judges
- Trigger: `tells` (PR 91) failed its held-out test: a hand-made mascot scored 1 tell, an AI render 0, and an independent rerun agreed.
- Hypothesis: the marks it counts also occur in hand-made pixel art, so a count cannot say who made a picture.
- Rule: never gate on it. If it causes trouble (a false alarm, confusion, a step relying on it) without helping, remove the command, its tests and its SKILL.md line.
- Evidence: the held-out run and its rerun, 2026-12-02. The owner kept it as report-only.
- Scope: skill (pixelwright-make, pxw.py tells)
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-02
