---
id: T-0344
title: Bring B-002 step 45 to the cart bridge's grip as settled, and add a reading of the lift's stall push
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0336]
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0344.md]
claimed_by: R-20261223-0520-worker-T-0344
---

## Goal

B-002 step 45 checks the cart plate for the grip that will be printed. Today it tells Tyler to expect wheels at 22.5 mm and to drill two holes;
since T-0336 the wheels are read at x ±20 and nothing is drilled.

## Context

- `human/bench/B-002-pick-rig.md` step 45 and its four Record rows (45 a to d), and the header line that calls the step "before drilling". Read its `Status:` first
- ADR-0016 Amendment 3 C7 item 9; `lanes/mech/findings/T-0336.md` (Impacts: qa; Proposed next tasks); `section_check.py` block "T-0336"
- `lanes/elec/scripts/lift_current.py` for the stall. T-0239 edits other steps of the same page: merge `main` before you push

## Acceptance criteria

- [ ] Step 45 and its rows say: nothing is drilled; the rear wheels expected at 20.0 mm (clear gap 16.1), a free 5.1 mm hole midway between them 12.9 mm in
      from the rear edge, side 65.0 or 65.5, thickness 3.0. Each pass limit is traced to a row of block "T-0336"
- [ ] Each reading outside its limit says what happens next: which figure moves in the bridge and who moves it; a missing middle hole is one 5.1 mm hole drilled there
- [ ] A step reads the push up at the cup with the lift stalled at the configured current, on a kitchen scale the page already lists or adds, with
      its limit (both bought plates yield first at 63 N on `[assumed]` terms) and what a higher reading means (the current comes down: `fw`, `elec`).
      It says how the stall is kept short and what must be homed again after it
- [ ] `Status: requested` stays; nothing is shown as awaiting approval; the bench page checks pass
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The other bench rows (T-0239); drawing the bridge (T-0319)

Created by R-20261223-0312-reviewer (2026-12-23) from T-0336's review.
