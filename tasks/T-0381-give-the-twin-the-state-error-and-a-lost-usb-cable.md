---
id: T-0381
title: Give the twin the firmware state error and a lost USB cable, so the service's recovery needs no stand-in
lane: sim
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0349]
needs: none
outputs: [simulation/twin/, software/service/test_pickplace.py, lanes/sim/findings/T-0381.md]
claimed_by:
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
