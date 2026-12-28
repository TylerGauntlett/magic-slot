---
id: T-0481
title: Write the bench page for the first build, with a pass mark for everything the design left to the first machine
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [human/bench/B-007-first-build.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0481.md]
claimed_by: R-20261228-2103-worker-T-0481
---

## Goal

Many findings end with "first build decides". Nothing collects them: Tyler would build the machine and not know what to look at, in which order, or what a miss changes. One bench page, B-007, read at the assembly guide's own steps, with a mark for each reading.

## Context

- `lanes/qa/INBOX.md`: the synthesizer's line of R-20261226-0603 (what the notes of 2026-12-25 and 26 would put on the page) and the lines since
- From the notes of 2026-12-26 and 27: TH-P16's second mark, closed by reading `level_cal` after the first calibration (`lanes/qa/findings/T-0471.md`); whether a hand reaches the coupler from above with the mast in the tower (`SETUP.md` step 4.8); the lid sensor left without glue (C-2200, `USER_MANUAL.md` chapter 17); whether the dry thread locker's drag hides the light torques of ADR-0016 C7 and C8 (`lanes/bom/findings/T-0350.md`); whether the film ring turns by hand and stays (B-001 step 7d already asks: cite it, do not repeat it)
- `human/bench/B-006-base-joint.md` for the form of a page; `lanes/qa/thresholds.md` section 9 (who writes a verdict)
- `grep -rn "first build" sync/DIGEST.md lanes/*/RECORD.md | head -40` for the rest; read findings by section only

## Acceptance criteria

- [ ] `human/bench/B-007-first-build.md` exists, `Status: requested`, in the order of `ASSEMBLY.md` and `SETUP.md`: each reading names the guide step at which it is taken, what is read with which tool, its pass mark, and what changes on a miss (the constant, part or step).
- [ ] Every reading has a row in `lanes/qa/thresholds.md` with an evidence tag; a mark computed by a script is held to it the way check 7 of `release_checks.py` holds B-002's.
- [ ] The page repeats no reading B-001 to B-006 already take; where one of those pages measures the same thing earlier and cheaper, it says so.
- [ ] The page names nothing to buy that the register does not hold (`bom` starts on `human/bench/**`).
- [ ] The finding lists every "first build" statement it found and where it went (the page, another bench page, or dropped with a reason), so a later reader can see none was lost.
- [ ] `release checks`, `bom` and `board` pass. Finding written with Impacts (docs: which guide steps should name a reading), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Running anything. Changing a design because a reading looks likely to miss: propose it.
- A snap coupon (`lanes/cad/findings/T-0333.md` proposes one): say in the finding whether B-006 step 3.4 makes it unnecessary.

Created by R-20261227-0530-synthesizer (2026-12-27): the proposal kept since 2026-12-25, made a task now that qa holds one ready task.

## Amendment (R-20261227-0657-reviewer, 2026-12-27)

From T-0368 (#645, `lanes/sim/findings/T-0368.md`, Impacts: qa), because this task edits `lanes/qa/thresholds.md` anyway:

- [ ] TH-Y3 and its row in `human/bench/B-002-pick-rig.md` (step 23) are judged by the largest difference between any two closings (max − min), at most 0.55 mm (`SEAT_MM` in `software/service/pickplace.py`), not by
      ±0.5 mm against the first: the service compares a closing with the one at the last calibration, so ±0.5 mm of the first allows 1.0 mm, which it cannot take. The readings of step 23 stay as they are.
