---
id: T-0358
title: Say what a lift that stalls at speed adds to the static push, against the same limits
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0344]
needs: none
outputs: [lanes/mech/section_check.py, lanes/mech/findings/T-0358.md]
claimed_by: R-20261223-1808-worker-T-0358
---

## Goal

Every stall row takes the motor's steady push, 51 N at the cup, with 9 N to spare to the first limit. A lift that runs into a hard stop also spends the
momentum of its motor, screw and carriage. The project knows whether that breaks a printed part, and what to do about it if so.

## Context

- `lanes/qa/findings/T-0344.md` ("Not covered", and the limits: 60 N for the root block's M3 seats, 63 N for the lift plate); B-002 step 39 (c) reads the slow stall only
- `section_check.py` blocks "T-0318" and "T-0336"; `lanes/elec/scripts/lift_current.py`; `lanes/fw/home_overtravel.py` (a model of the lift running past a trip)
- ICD-03 section 5: the lift's speeds (`max_z_velocity`, the touch and homing speeds), and which moves come down toward cards with the cup's switch watched

## Acceptance criteria

- [ ] The moves that can meet a hard stop if one switch fails are listed with their speeds, from ICD-03 and the macros, upward and downward.
- [ ] For each, the peak push is worked out from the motor's rotor, the screw, the moving mass and the stiffness it stops against (cup and plunger, or
      metal and print), at the least and the most stiffness; each input carries its tag.
- [ ] Rows in `section_check.py` compare it with the same limits as the steady stall. A row that does not hold says so and names the remedy: a lower speed
      near a stop (`fw`), less current (`elec`) or a stronger part, with the cheapest to undo first.
- [ ] The finding says whether B-002 should read it, and how, or why a slow reading is enough.
- [ ] Evidence tags; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Changing a speed or a current (`fw`, `elec`); redrawing a part (`cad`); editing B-002 (`qa`).

Created by R-20261223-0746-reviewer (2026-12-23) from review of T-0344 (#433).

## Amendment (R-20261223-1711-reviewer, 2026-12-23)

From T-0374 (#462; ADR-0016 C8): the lift screw now stands on the motor's cut shaft, so every push and pull of the lift ends in the motor's bearings or the coupler's set screws.

- [ ] A NEMA 17's allowed push along its shaft is read from a maker's page (17HS19-2004S1's own if one says it) and compared with the lift's 11 N at rest and 51 N at a stall.
- [ ] The other way: when the cup is pushed down onto something, the screw is pulled **up**, off the shaft, and only the coupler's four set screws and its springy body hold it. A row
      says what they hold, and how far the coupler stretches at the touch's force and at a stall. If either does not hold, the remedy is named (C8's way back is a
      motor with its lead screw in one piece), before the order is placed.
