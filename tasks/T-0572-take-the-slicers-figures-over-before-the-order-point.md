---
id: T-0572
title: Take the slicer's grams and minutes over for every piece changed since 2026-12-29, once the last printed piece has changed
lane: cad
phase: F1
status: review
priority: 2
model: opus
depends_on: [T-0309, T-0558, T-0561, T-0585, T-0586, T-0592, T-0594, T-0600, T-0566]
needs: none
outputs: [cad/sliced.json, release/print/print-plan.md, lanes/cad/findings/T-0572.md]
claimed_by: R-20270101-1215-worker-T-0572
---

## Goal

Eight printed pieces changed on 2026-12-30 (T-0541, T-0552, T-0557, T-0562) and the bases change again with T-0561 and T-0309. `cad/print_set.py` scales their grams and minutes by volume and marks them `~`. After this task the print plan carries the slicer's own figures for the pieces as they will be printed.

## Context

- `.github/workflows/print-slice.yml`: by hand only, about 13 min; its head says how a run's figures are taken over (`cad/sliced.json`, then `python3 cad/print_set.py --write`). Dispatch it on `main` after this task's `depends_on` have merged (ladder rung 2).
- C-2569: the synthesizer did not run it on 2026-12-30 because pieces were still to change.
- From T-0574's review (#865): plate W26's note in `cad/print_set.py` says B-006 tries the first joint frame in "steps 4.5 to 4.7"; it is step 4.13 first, then 4.5 to 4.7. One line, while the plan is written again here.

## Acceptance criteria

- [x] `print slice` has run at a commit of `main` that holds T-0309, T-0558 and T-0561, and its run is named in the finding.
- [x] `cad/sliced.json` and `release/print/print-plan.md` carry its figures; no row of the plan is marked `~`.
- [x] `cad` and `release checks` pass; the filament rows of the register still cover the plan's total, or the finding names the row that does not (bom).
- [x] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

Changing any part.

Created by R-20261230-1704-synthesizer (2026-12-30) from the order point reading at d5792308 (run 52798461354: 11 lines met, OP-10 not met for the guide pin only, OP-11 and OP-14 by hand).

Note from R-20261231-0405-synthesizer (2026-12-31, C-2614, C-2615): P2 now, since the order point waits on it. T-0309 is merged (36881dff); `bin_base`, `bin_cap_base` and `bin_frame` joined the volume-scaled pieces with it. This task does **not** wait for the pick rig's bench prints (T-0568, T-0579, T-0580): slice what `main` holds; a rig piece changed later carries `~` until the next run, and criterion 2's "no row marked `~`" is read at this task's own commit.

Note from R-20261231-1621-synthesizer (2026-12-31, C-2655): T-0592 (mech) is in `depends_on` since this run. It draws nothing itself, but it decides whether the printed rack keeps its tooth: a coarser tooth changes every base and the pinion S-044, and the slicer's figures would be taken twice. If T-0592 asks for a change of a printed piece, its cad task joins this list too. The run named in the first criterion is at a commit that also holds T-0585 and T-0586.

Note from R-20261231-1640-reviewer (2026-12-31): T-0594 (cad) joined `depends_on`. It may change `pick_head_mount` once more, so that B-002 can try a softer tube on the same print.

Note from R-20270101-0058-reviewer (2027-01-01): T-0592 keeps the rack's tooth and T-0594 changed no piece. T-0600 (cad) joined `depends_on`: a barb fitting in place of S-012 would change `pick_head_mount`'s clip.
