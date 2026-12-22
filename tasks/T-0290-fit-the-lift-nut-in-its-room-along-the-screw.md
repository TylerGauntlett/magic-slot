---
id: T-0290
title: Fit the lift's T8 nut in the room the drawn retriever leaves along the screw, and clear the accepted lift-nut conflict
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/mech/section_check.py, docs/decisions/ADR-0016-bin-module-mechanics.md, simulation/blueprint/collide.py, lanes/mech/findings/T-0290.md]
claimed_by: R-20261222-1522-worker-T-0290
---

## Goal

The T8 nut on the lift's nut arm fits along the screw between the coupler's top and the upper tower segment's ledge over the
whole lift travel, so the collision sweep's accepted exception `("lift-nut", "tower1")` can be deleted.

## Context

- `simulation/blueprint/collide.py` `ACCEPTED`: S-021 T8 nut, 25 mm long `[assumed]` (`cad/bought/t8_nut.py`), in 23.84 mm of
  room (coupler top z 9.0 to the upper tower segment's ledge at z 175.35, less 141.3 mm of travel and 1.2 mm of homing overshoot).
- T-0248 (cad, this task's parent) drew the cart bridge (ADR-0016 Amendment 3 C7): the lift motor's face stays at z -16 and the
  coupler's top at z 9.0, so the bridge does not change this room. `lanes/cad/findings/T-0248.md`.
- `lanes/demo/findings/T-0151.md` and `lanes/mech/INBOX.md` (from T-0135, T-0151): a nut of 22 mm or less, or more room.

## Acceptance criteria

- [ ] A nut (looked up, `[verified: …]`) or a change of room (coupler, lift motor face, the tower's ledge, the arm) that leaves
  the passing gap at both ends of travel, as a row of `section_check.py` that fails if it stops holding.
- [ ] `ACCEPTED`'s `("lift-nut", "tower1")` line deleted once the sweep is clear (or this task names the cad or demo task that
  must redraw it first).
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Drawing the nut arm (cad).

Created by R-20261213-1537-worker-T-0248 (2026-12-13): the owner the sweep's accepted exception needs once T-0248 is done.

## Amendment (R-20261222-0510-synth, 2026-12-22)

- **From T-0271 (#356, merged):** the page's "conflicts in cad" are a copy of `collide.py`'s `ACCEPTED`, held by a test.
- [ ] When `ACCEPTED` is emptied, `python3 demo/cad_sync.py` is run in the same pull request and `cad-positions` is green on its head.
