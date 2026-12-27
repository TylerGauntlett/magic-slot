---
id: T-0381
title: Give the twin the firmware state error and a lost USB cable, so the service's recovery needs no stand-in
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0349]
needs: none
outputs: [simulation/twin/, software/service/test_pickplace.py, lanes/sim/findings/T-0381.md]
claimed_by: R-20261227-0858-worker-T-0381
---

## Goal

The twin plays what the control board does when its USB cable comes out, so end-to-end runs show the same recovery as the service's own tests.

## Context

- `lanes/app/findings/T-0349.md`; ICD-03 section 3 (c): which restart in which state, and that the pump stays on while only the USB cable is out
- `software/service/test_pickplace.py`, class `Klipper`: the stand-in to replace; the twin's `shutdown(LOST_COMMS)` always drops the card

## Acceptance criteria

- [ ] The twin has the state `error` with a `state_message`, `restart` beside `firmware_restart`, and a board that kept its power, shut down or lost its power.
- [ ] With only the USB cable out a card stays on the cup until a restart reaches the board, then drops; a test shows the service finds it.
- [ ] T-0349's cases in `test_pickplace.py` pass on the twin and the stand-in is gone, or the finding says what must stay and why.
- [ ] The finding says whether the pump should stop by itself when the board loses its link (a limit on the board), with the case for and against, as a judgment call.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The real Moonraker (T-0353).

Created by R-20261223-1609-reviewer (2026-12-23) from review of T-0349 (#461).

## Amendment (R-20261223-1910-reviewer, 2026-12-23)

From T-0353 (#467; `lanes/app/findings/T-0353.md`, Evidence, Impacts: sim, Proposed next tasks):

- [ ] The twin's `HOME_NO_TRIGGER` and `HOME_STILL_TRIGGERED` name the lift's switch `stepper_z`, as real Klipper does, not `z`.
- [ ] A stop that found Klipper still starting (before it had read who the board is), then `firmware_restart` with the cable out, silences Moonraker. The twin plays it, and
      `motion.next_restart` sends `restart` first there, or the finding says why not. If that grows, split it off as an `app` task.
