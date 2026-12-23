---
id: T-0357
title: Settle how the lift nut's arm is fixed to the lift plate, so that it can be drawn
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0338]
needs: none
outputs: [docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/mech/section_check.py, lanes/mech/findings/T-0357.md]
claimed_by: R-20261223-0918-worker-T-0357
---

## Goal

The arm that carries the lift nut is only an envelope: nothing says what holds it to the lift plate. ADR-0016 says it, with checks, so that `cad` can
draw and print it. T-0290, T-0318, T-0322 and T-0338 each left it open.

## Context

- ADR-0016 Amendment 3 C7 item 8 (the plate's holes, the row "Nut arm") and C8 (the nut, its hole and counterbores)
- `lanes/mech/findings/T-0318.md` ("Proposed next tasks": one print with the root block is an option), `T-0290.md`; `lanes/cad/findings/T-0338.md`
- `lift_plate()`, `"lift nut arm"` in `cad/parts/retriever_envelope.py`; `cad/parts/beam_root.py`; `section_check.py` blocks "T-0290", "T-0318"

## Acceptance criteria

- [ ] At least two ways are compared: the arm as part of the root block's print, and its own print on holes the plate already has. One is chosen, as a judgment call.
- [ ] Rows in `section_check.py` hold the chosen one: its fixing and its root at a lift stall both ways (the push `LC_STALL_N` and the full current's), the
      screws, heads and keys reachable in item 8's order, and the wheels' axle heads, reach motor, rib and lift motor cleared by the passing gap.
- [ ] The nut still finds its own centre on the screw as C8 needs, and can be changed without taking the block off the plate, or the finding says why not.
- [ ] If it prints with the root block, the print direction is settled with it (T-0338 proposed printing the block on its cap side, so that the lip bends along its
      layers), with the supports of each way compared from `lanes/qa/overhang_scan.py`'s rules or by reasoning.
- [ ] ADR-0016 C7 or C8 gains the item with every figure `cad` needs; the finding proposes the drawing task and names any screw the register lacks.
- [ ] Evidence tags; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Drawing it (`cad`); the lift nut itself (C8, T-0322); the cart bridge (T-0319).

Created by R-20261223-0746-reviewer (2026-12-23) from review of T-0338 (#432).
