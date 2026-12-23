---
id: T-0374
title: Settle the lift coupler's height over the motor's raised ring, and correct two lines of the carriage's assembly order
lane: mech
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0357]
needs: none
outputs: [docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/mech/section_check.py, lanes/mech/findings/T-0374.md]
claimed_by: R-20261223-1455-worker-T-0374
---

## Goal

The lift coupler, the motor's raised ring and the lift nut's arm have room for each other with the cup on a bare pocket floor, in figures T-0365 can
draw. ADR-0016 C7's order can be followed with the screws that are bought.

## Context

- `lanes/docs/findings/T-0292.md`, Evidence rows 1 to 3 and Impacts (mech). The ring is 22 mm across and 2 mm high (`PILOT_D`, `PILOT_H` in
  `cad/bought/nema17.py`, the height `[assumed]`); the coupler is 18 mm across, so it stands on the ring or above it, not on the face
- `COUPLER_TOP` and `C_COUPLER` in `lanes/mech/section_check.py`; the row "T-0290 lift nut and its arm: to the coupler under them" (2.50 mm, 0.5 left)
- ADR-0016 Amendment 3 C7 items 1 and 7, C8's table ("Gap at the bottom", "a longer coupler"); `cad/bought/coupler_5x8.py`, `cad/bought/t8_screw.py`
- F-017 and F-011 are Phillips countersunk screws (`release/bom/bom.csv`)

## Acceptance criteria

- [ ] `section_check.py` stands the coupler where it can stand (ring height from the source, plus the gap that keeps it off the ring), and every row that
      reads its top passes with at least the lane's gap; what moved (arm, coupler, travel, a shorter coupler) is chosen by the cheapest to reverse.
- [ ] The shaft's and the lift screw's grip in the coupler is checked at that height: the 24 mm shaft and the 182 mm screw still reach far enough in.
- [ ] C7 says when the coupler goes on: before the motor goes under the shelf, unless its lower screw can be reached after (the guide's step 4.4 assumes before).
- [ ] C7 item 1 says how a Phillips flange screw is kept to about 0.03 N m, or names a socket screw that fits the same hole as a proposed register change.
- [ ] C8's table carries the new figures; T-0365 and T-0375 are told in the finding's Impacts what changed.
- [ ] Evidence tags; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Drawing the arm (T-0365); the guide's steps (T-0375).

Created by R-20261223-1412-reviewer (2026-12-23) from review of T-0292 (#453).
