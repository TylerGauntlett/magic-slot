---
id: T-0336
title: Fit the cart bridge's grip between the cart plate's rear wheels, which a seller's drawing puts at x ±20
lane: mech
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0318]
needs: none
outputs: [docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/mech/section_check.py, lanes/mech/findings/T-0336.md]
claimed_by: R-20261223-0057-worker-T-0336
---

## Goal

ADR-0016 C7 item 4 has a grip on the bought cart plate that fits the plate as a seller draws it, so cad can redraw the bridge (T-0319).

## Context

- `lanes/mech/findings/T-0318.md` (Evidence; Proposed next tasks, first line); ADR-0016 Amendment 3 C7 item 4 and its note
  "The tongue above does not fit"; `section_check.py` blocks "T-0286" (d) and "T-0318" (e), `KP_*`, `BR_TONGUE`, `WHEEL_X`
- As it stands the ±8.5 tongue overlaps both rear wheels by 0.45 mm. At most 12.1 mm fits between them, and that width passes 10 MPa at
  T-0286's stall. Options named there: a wider flange above the wheels' tops; the plate's own free holes at x 0 and ±10; the
  set current's stall in place of the full 139 N.

## Acceptance criteria

- [ ] C7 item 4 (or a dated item) gives the grip's figures: its outline, its screws and where they go through the plate, clear of the wheels by
      2 mm and of the plate's own holes and slots.
- [ ] The stall used is stated once for bridge and lift plate alike, with its reason. T-0318 uses 59 N at the cup, tagged from
      `lanes/elec/scripts/lift_current.py` at 0.306 A and efficiency 0.4; that script's own sum there is about 51 N (40.1 + 10.8). Say where
      59 comes from or correct it, with the rows and ADR figures that rest on it.
- [ ] The cart plate's net section (173 MPa with the rear column's five holes out, at the full current) holds at that stall, or the eccentrics' side is fixed.
- [ ] `WHEEL_X`'s other rows are re-checked at ±20.0, and the two "does NOT fit / does NOT hold" rows of block "T-0318" (e) are replaced by rows that hold.
- [ ] The finding lists each constant cad moves in T-0319, and each screw bom changes in T-0337. Evidence tags; Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Drawing it (T-0319); the lift side (T-0338); B-002 step 45's figures (qa, once this is settled).

Created by R-20261223-0013-reviewer (2026-12-23) from T-0318's review.
