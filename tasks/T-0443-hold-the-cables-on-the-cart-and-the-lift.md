---
id: T-0443
title: Hold the cables and the tube between and after the two cable chains
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0422, T-0445]
needs: none
outputs: [cad/parts/loop_arm.py, cad/parts/mast_loop_foot.py, cad/parts/reach_motor_mount.py, cad/parts/beam_root.py, docs/interfaces/ICD-02-electrical.md, lanes/cad/findings/T-0443.md]
claimed_by: R-20261225-0748-worker-T-0443
---

## Goal

The bundle that leaves the track loop reaches the mast loop's foot, and then the beam's root, tied down all the way. Today three of its five stretches over the cart are free but held by nothing, and one of them lies where the reach motor comes
down: a loose cable there is what the lift lands on.

## Context

- `lanes/elec/findings/T-0422.md` ("What the drawing does not have"); ICD-02 section 4, "The way over the cart"; `WAY` and `LIFT_WAY` in `lanes/elec/scripts/cable_runs.py`
- `cad/parts/loop_arm.py` (P-034), `mast_loop_foot.py` (P-035), the reach motor mount (P-029), `beam_root.py` (P-028; T-0417 and T-0418 just changed it)

## Acceptance criteria

- [ ] Loop arm: what ties the bundle down behind the post, at z −28.5 or lower, under the reach motor at the lift's lowest (z −21.2); a tie and a motor cable's plug go through the slot beside the track motor, or the finding says how they pass.
- [ ] Behind the track motor: an eye or a slotted tab near X +83, y 235 that holds the bundle off the wall-end switch.
- [ ] On the lift: something to tie the wires to behind the reach motor mount and where they come onto the beam's root, clear of the reach's and the lift's home switches and of the keys that set them.
- [ ] `way_problems()` still finds the way free; ICD-02's "What holds it" column says what is drawn; the ties are counted for `bom`.
- [ ] `cad`, `demo`, `elec cables`, `sim twin` and `board` are green; the pieces' support rows and print notes follow.
- [ ] Finding written with evidence tags, Impacts (elec, docs: T-0424, bom, demo), Proposed next tasks and Judgment calls (do not number calls yourself).

If the lift's holders are too much for one session, do the cart's first and leave the lift's as a child task.

## Out of scope

- Another chain (T-0423 picks what is bought); drawing the motors' connectors.

Created by R-20261224-2209-reviewer (2026-12-24) from review of T-0422 (#540).
