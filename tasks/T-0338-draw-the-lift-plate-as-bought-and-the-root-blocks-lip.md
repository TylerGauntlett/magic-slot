---
id: T-0338
title: Draw the lift plate as bought and the root block's lip that meets it
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0318]
needs: none
outputs: [cad/parts/beam_root.py, cad/parts/retriever_envelope.py, lanes/mech/section_check.py, cad/, demo/, lanes/cad/findings/T-0338.md]
claimed_by: R-20261223-0506-worker-T-0338
---

## Goal

The lift side of the retriever is drawn as ADR-0016 C7 item 8 settles it. Split from T-0319, whose bridge half waits for T-0336.
**Nobody prints P-028 before this is done.**

## Context

- ADR-0016 Amendment 3 C7 item 8; `lanes/mech/findings/T-0318.md`, the table "What cad moves in T-0319": this task takes every row of it
  but `FOOT_TOP`, which is the bridge's (T-0319)
- `lanes/mech/section_check.py` block "T-0318" (`LC_*`, `KP_*`); the web stays at y 198.55 to 208 and the flange still ends at 209.5

## Acceptance criteria

- [ ] `beam_root.py`: seat at y 214.5, the lip, the M4 and M3 holes with their counterbores, the axle heads' pockets, the 3 mm key way; its
      overhang and support notes follow the new lowest face.
- [ ] `retriever_envelope.py`: the lift plate 65.5 square at y 214.5 to 217.5, its wheels and the block where item 8 has them; the nut arm's front stays at y 210.
- [ ] `section_check.py` reads the drawing's figures: `LIFT_PLATE_Y0` moves without moving the web or the flange, and the "as drawn" rows that no longer
      describe the drawing are retired.
- [ ] Until T-0319 lowers the bridge's foot 0.5 mm, the foot row that does not hold (1.5 against 2.0 mm) is named as open, not hidden.
- [ ] `cad`, `cad-positions`, `collide` and `demo` are green; the blueprint shows the plate at its real place.
- [ ] Evidence tags; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The cart bridge (T-0319); the lift nut (T-0322); how the nut arm is fixed (not settled: proposed in T-0318's finding).

Created by R-20261223-0013-reviewer (2026-12-23) from T-0318's review.
