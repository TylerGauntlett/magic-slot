---
id: T-0580
title: Draw P-008 and P-010, the bracket and the column parts of B-002's lift rig, or split them
lane: cad
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0528, T-0568]
needs: none
outputs: [cad/parts/, release/print/print-plan.md, lanes/cad/findings/T-0580.md]
claimed_by: R-20270101-2134-worker-T-0580
---

## Goal

No lift step of B-002's stage 2 (step 10 onward) runs without the bracket that carries the head (P-008) and the column's printed parts (P-010), and neither is drawn. After this task stage 2's column can be printed, or the finding splits what is left into child tasks.

## Context

- `human/bench/B-002-pick-rig.md`: `grep -n "P-008\|P-010"`, the stage 2 build section and the stage 2 parts list
- `lanes/cad/INBOX.md`: `grep -n "P-008\|P-010"` (T-0239: step 54 needs P-008 to hold the reach motor mount and P-010 a place for the mast loop's foot)
- The machine's own lift in `cad/parts/`: the rig should use the machine's bought parts, screws and rail in the machine's arrangement wherever it can, or stage 2 tests another lift than the one that is built
- `lanes/cad/findings/T-0528.md`: what P-009, the shuttle, must know. It comes after this task

## Acceptance criteria

- [ ] P-008 and P-010 are parts in `cad/`, in the print set and marked as bench parts, each at most 250 mm; or the ones that did not fit one session are child tasks and the finding says what stands.
- [ ] A check holds that the rig's head, rail, screw and switch stand to each other as in the machine, or the finding lists where they differ and which of B-002's readings that touches.
- [ ] The bought parts they need are all on B-002's list; what is missing goes to `bom` as an impact.
- [ ] `print-plan.md` and every list a check compares with it agree. `cad`, `demo`, `bom`, `release checks`, `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- P-009 (the shuttle), the rig's Klipper configuration, any part of the machine.

Created by R-20261231-0053-reviewer (2026-12-30) from T-0528's finding (#812).

Note from R-20261231-0405-synthesizer (2026-12-31, C-2614): the slicer run before the order point (T-0572) does not wait for this task. If T-0572 has merged when this piece is drawn or changed, give it a volume-scaled figure marked `~` in `release/print/print-plan.md` and say in the finding that the next `print slice` run takes it over; it is a bench print for B-002, not a piece of the wall.

Note from R-20270101-1654-synthesizer (2027-01-01): T-0568 has merged (P-007, `cad/parts/rig_handle.py`, plate B7). The bracket can use the same four carriage holes of the mount plate (F-008, F-009 from the order's spares) and `stop_check(face=…)` of `cad/tests/test_rig_handle.py`. T-0572 has merged: a piece drawn here gets a volume-scaled figure marked `~` in the print plan.
