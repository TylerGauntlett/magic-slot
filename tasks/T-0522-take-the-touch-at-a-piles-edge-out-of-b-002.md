---
id: T-0522
title: Take the touch at a pile's edge out of B-002, and retire the script behind it
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0516]
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0522.md]
claimed_by: R-20261229-1002-worker-T-0522
---

## Goal

Since T-0516 no calibration touch comes down on what lies in a pocket, so B-002 step 11c (40 touches at the edge of a pile, TH-P22) decides nothing. Tyler's bench page stops asking for it before he runs it.

## Context

- `lanes/sim/findings/T-0516.md` (Impacts, first line; Evidence, "What each kind of touch meets") and `lanes/qa/findings/T-0488.md` (why the step was added); C-2407 says to drop it once the search has changed
- `human/bench/B-002-pick-rig.md` step 11c and its Record row; `lanes/qa/thresholds.md` TH-P22 and TH-H5
- `lanes/qa/pile_edge_points.py`: it lays its own head over a twin that has one now, so its printed figures are no longer what they say
- `docs/interfaces/ICD-03-motion.md` section 6 (b) for the figures at touch sd 0.050 and 0.070

## Acceptance criteria

- [ ] Step 11c, its Record row and TH-P22 are gone from the page and the thresholds, no step after it is renumbered without its references following, and a line says why (T-0516).
- [ ] `pile_edge_points.py` is removed with everything that starts or names it as live (tests, path filters), or the finding says what it is still for.
- [ ] TH-H5's quoted worst figures are those of the search as it is now, read from ICD-03 or `calibration_sim.py`; its pass line does not move.
- [ ] Any other bench page or threshold that quotes the calibration's old start points, touches or minutes is corrected.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The search itself, and step 11b (touch repeatability on a slope), which still stands.

Created by R-20261229-0811-reviewer (2026-12-29) from T-0516's finding (#735).
