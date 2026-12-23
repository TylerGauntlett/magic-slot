---
id: T-0330
title: Bring ICD-01's striker and hard stop rows, and B-006's striker steps, to the wall-end switch as drawn
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0305]
needs: none
outputs: [docs/interfaces/ICD-01-mechanical.md, lanes/mech/section_check.py, human/bench/B-006-base-joint.md, lanes/mech/findings/T-0330.md]
claimed_by: R-20261223-0117-worker-T-0330
---

## Goal

ICD-01 section 6 says how the wall-end switch and the cap's striker leaf are drawn and set. T-0305 drew them and found two
statements that do not hold: the leaf is not full width to its top, and the switch cannot be set in the cap with a hex key.

## Context

- `lanes/cad/findings/T-0305.md` (Evidence, Impacts: mech, qa); `cad/parts/track_motor_mount.py` `wall_end()`, `WE_SET`;
  `cad/parts/bin_shell.py` `LEAF_RELIEF`; calls C-1543 and C-1544
- ICD-01 section 6: the rows "Striker and wall-end switch: the count", "Striker: a leaf", "Hard stop"
- `human/bench/B-006-base-joint.md`: the parts row of the end cap base, steps 3.6 to 3.9. Read its `Status:` first
- T-0247 also edits ICD-01 section 6: merge `main` before you push

## Acceptance criteria

- [ ] The striker row states the relieved corner as drawn (above Z_bin −15 the leaf starts at Y_bin 230.9), and
      `section_check.py` reads it from the drawing or fails when the two differ
- [ ] The hard stop row gives the bench setting (caliper reading of the cap's leaf face to its stop face, less 2.5 mm, set
      from the mount's far edge to the lever at its click) in place of the 2.5 mm hex key
- [ ] The ±0.2 mm setting figure is budgeted for that method (two caliper readings and the click), each term tagged; the
      trip's tolerance and the 0.74 mm left for `MEASURE_WALL` are recomputed if it changes. If it does not close, the
      cheapest change is chosen and recorded
- [ ] The row says what a switch at the sheet's lowest OP (5.3) does: the leaf reaches the case 0.2 mm before the lever has
      used its overtravel, after the trip; and whether that is accepted or such a switch is measured and set aside
- [ ] B-006's cap row and steps 3.6 to 3.9 describe the leaf as drawn (8 mm wide, 6.1 mm over the relief), and the finding
      says whether any reading changes
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The assembly guide's step (T-0292, amended); redrawing the switch or the leaf (cad)

Created by R-20261222-2112-reviewer (2026-12-22) from T-0305's review.
