---
id: T-0318
title: Settle the lift carriage on the bought 3 mm gantry kit, so its plate meets the root block
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0286]
needs: none
outputs: [docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/mech/section_check.py, lanes/mech/findings/T-0318.md]
claimed_by: R-20261222-2219-worker-T-0318
---

## Goal

The lift carriage is the same bought kit as the cart (S-024): a 3 mm plate on 6 mm spacers. On those its plate's front face
stands at y 214.5, and the root block is bolted to y 210 as drawn. One of the two moves, and ADR-0016 says which.

## Context

- `lanes/mech/findings/T-0286.md` (Proposed next tasks), ADR-0016 Amendment 3 C7 item 4 ("The bought plate is 3 mm")
- `lanes/mech/section_check.py`: `LIFT_PLATE_Y0`, `lift_front`, `KIT_PLATE_Z`; block "T-0286" (d)
- `cad/parts/beam_root.py`, `cad/parts/retriever_envelope.py` (the lift plate, its wheels, the nut arm): read, not changed here
- T-0290 fits the lift nut in its room and T-0287, T-0247 edit `section_check.py`: merge `main` first, keep both sides.

## Acceptance criteria

- [ ] C7 (or a dated correction to it) states the lift plate's y range on the kit's spacers, and whether spacers are added or the
      root block's seat moves, with the reason. Any extra spacer is named for `bom` as a part that exists, looked up.
- [ ] The rows that depend on it (web and rib to the lift plate and nut arm, the reach's overhang and its bending, the lift
      wheels, the plate's own bending at a stall) are recomputed for the choice, each failing if it stops holding.
- [ ] The row "lift plate as bought … does NOT meet the root block" is replaced by one that holds.
- [ ] The finding lists every constant `cad` must move in T-0319. Allowed evidence tags only; Impacts, Proposed next tasks and
      Judgment calls written.

## Out of scope

- Drawing any of it (T-0319); the lift nut's room along the screw (T-0290)

Created by R-20261222-1411-reviewer (2026-12-22) from T-0286's review.
