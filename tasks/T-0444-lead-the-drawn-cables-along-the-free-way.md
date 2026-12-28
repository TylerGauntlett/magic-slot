---
id: T-0444
title: Lead the drawn cables along the way over the cart that is free
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0422]
needs: none
outputs: [demo/components.json, lanes/demo/findings/T-0444.md]
claimed_by: R-20261228-0926-worker-T-0444
---

## Goal

The page shows the cart's cables where they can lie. `w-loop-track` now passes under the track rail, where its saddles stand, and through the loop arm's post, the wall-end web and the mast loop's foot.

## Context

- `lanes/elec/findings/T-0422.md` (Impacts: demo); ICD-02 section 4, "The way over the cart"; `WAY`, `TO_TRACK_MOTOR`, `TO_LIFT_MOTOR`, `TO_WALL_END` and `LIFT_WAY` in `lanes/elec/scripts/cable_runs.py` (X from the mast; subtract 37 for the page's pose)
- `demo/components.json` `w-loop-track`, `w-loop-mast`, `y-home-switch` (T-0417 moved it; its wires end short of it)

## Acceptance criteria

- [ ] `w-loop-track` follows `WAY`, and the motors' and the wall-end switch's branches leave it where the script has them; the wires on the lift reach both home switches' lugs.
- [ ] A test fails when a drawn cable on the cart leaves the script's way by more than a stated distance, or the finding says why it cannot be held.
- [ ] `demo` and `board` are green.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- What holds the cables (T-0443). Any change to a printed part.

Created by R-20261224-2209-reviewer (2026-12-24) from review of T-0422 (#540).
