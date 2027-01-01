---
id: T-0579
title: Draw P-006, the pick rig's lip inserts, with a seat for them in the test pocket's wall
lane: cad
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0528]
needs: none
outputs: [cad/parts/, release/print/print-plan.md, lanes/cad/findings/T-0579.md]
claimed_by: R-20270101-1520-worker-T-0579
---

## Goal

B-002 step 8 tries a 0.5 mm and a 1.0 mm lip at the pocket's mouth. The inserts are not drawn, and P-005 as drawn has no place to hold one. After this task both can be printed, and the rig can stand in for the wall the machine has.

## Context

- `lanes/cad/findings/T-0528.md`, "Proposed next tasks": a window through the wall under the lead-in, filled by a plug from outside that carries the lip, leaves the slope as it is. It is a proposal, not a decision
- `cad/parts/rig_pocket.py` (`verify()`, and its test that nothing but the machine's pocket is missing from the block: the seat needs its own place in that test); `cad/parts/pocket_study.py` `_lip()`, the machine's lip
- `human/bench/B-002-pick-rig.md`: the printed-parts table (P-006: none, 0.5 mm, 1.0 mm) and steps 5 to 8; step 11b touches the lead-in's slope, which must stay smooth where the cup lands
- Rule 5 in `cad/README.md`: the lists a bench part goes into

## Acceptance criteria

- [ ] The inserts are parts in `cad/`, in the print set and marked as bench parts. The 0.5 mm one has the machine's lip, its figures taken from `_lip()` and not typed; a check holds it.
- [ ] With no lip wanted, the seat is filled flush (an insert without a lip) or leaves nothing a card's edge can catch on; the finding says which.
- [ ] Two P-005 still stand side by side at the machine's pitch with an insert in place, and the long side stays within `RIG_OUT_X`.
- [ ] B-002's row for P-006 says how an insert goes in and out. `print-plan.md` and every list a check compares with it agree.
- [ ] `cad`, `demo`, `bom`, `release checks`, `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- P-007 (T-0568), P-008 to P-010. When the lip is tried: T-0578.

Created by R-20261231-0053-reviewer (2026-12-30) from T-0528's finding (#812).

Note from R-20261231-0405-synthesizer (2026-12-31, C-2614): the slicer run before the order point (T-0572) does not wait for this task. If T-0572 has merged when this piece is drawn or changed, give it a volume-scaled figure marked `~` in `release/print/print-plan.md` and say in the finding that the next `print slice` run takes it over; it is a bench print for B-002, not a piece of the wall.
