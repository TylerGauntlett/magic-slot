---
id: T-0413
title: Give the vacuum pump and the valve seats drawn for the measured parts
lane: cad
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0412, T-0541]
needs: bench:B-002
outputs: [cad/parts/bin_shell.py, cad/tests/, lanes/cad/findings/T-0413.md]
claimed_by:
---

## Goal

The pump stands on something that suits its shape. Since T-0534 it is Kamoer's KVP04-1.1-24, 61 × 27 × 27 mm with a round motor; the drawing guesses a flat underside on four rubber feet. T-0541 does what the published
sizes allow before the order, the valve's screws included; this task does what only the measured pump can settle.

## Context

- `lanes/docs/findings/T-0399.md`, Evidence (the pump's row) and Impacts (cad); `release/guide/ASSEMBLY.md` steps 4.2 and 4.5
- `PUMP_FEET`, `STRAPS` in `cad/parts/bin_shell.py`; B-002 step 1's measurements of pump and valve
- **T-0566 (2027-01-01) has read the maker's drawing:** the pump is round from end to end, no flat under it (motor φ24, 19 long; head φ27; ports φ4, 9 apart). `PUMP_FEET` and `foot_pad()` carry it so since then; `PUMP_UP` is 6.0 because the suction port
  must stay in line with its tube (0.5 mm over the deck's rib). What is left here: the measured pump against those sizes, whether the feet's adhesive holds on a round side, and the shaking.
- B-006's prints: a change to `bin_base_board` makes an earlier print stale

## Acceptance criteria

- [ ] The pump's seat and the valve's slots fit B-002's measurements `[measured: B-002]`, keep the pump's shaking off the floor, and leave the front wire lane free.
- [ ] The blueprint shows the parts at their measured size; `cad`, `demo` and `board` are green.
- [ ] Finding written with evidence tags, Impacts (docs: steps 4.2 and 4.5; bom: S-072 if the feet go), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The tubes (T-0414).

Created by R-20261224-1021-reviewer (2026-12-24) from review of T-0399 (#507).
