---
id: T-0568
title: Draw P-007, the pick rig's hand handle, with the face that stops the plunger, and say so in B-002
lane: cad
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0557]
needs: none
outputs: [cad/parts/, human/bench/B-002-pick-rig.md, release/print/print-plan.md, lanes/cad/findings/T-0568.md]
claimed_by: R-20270101-0816-worker-T-0568
---

## Goal

B-002 stage 1 holds the pick head by hand on P-007, which is not drawn. Since T-0557 the plunger stops against the reach carriage's face, and on the hand rig there is no carriage: without a flat face there the plunger runs on, and step 18's second reading ("the end of the plunger travel") means nothing. After this task the handle can be printed and gives the same 4.0 mm stop as the machine.

## Context

- `lanes/cad/findings/T-0557.md`, Impacts (`qa`) and "Which side moved"; `cad/parts/pick_head.py`: `STOP_X`, `STOP_TOP`, `carriage_face()`, `stop_check()`, `CAGE_SCREWS`
- `human/bench/B-002-pick-rig.md`: the printed-parts table, build steps G and H, step 18, "Head geometry" (it asks for 5 mm of travel, 4 to 6; the head has 4.0). The handle hangs from the plate's three screws
- `cad/print_set.py` and `print-plan.md` (P-007, "Not drawn yet"); T-0528 draws P-005 for the same rig

## Acceptance criteria

- [ ] P-007 is a part in `cad/`, exported and in the print set, marked as a bench part the machine does not contain. A flat face stands on the mount plate's upper side over the hub's top; a check holds that the plunger meets it at `TRAVEL`, not before, and that spring boss, belt clamp, nuts, fitting and wires have room.
- [ ] B-002 says what stops the plunger on the hand rig, and refuses a cage, plate or plunger printed before T-0557, in the place where it already refuses one from before T-0408.
- [ ] `print-plan.md` and every list a check compares with it agree.
- [ ] `cad`, `demo`, `bom`, `release checks`, `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The other undrawn rig parts (P-005: T-0528; P-006, P-008 to P-010). The head's own shape.

Created by R-20261230-1337-reviewer (2026-12-30) from the review of T-0557 (#787).

Note from R-20261231-0405-synthesizer (2026-12-31, C-2614): the slicer run before the order point (T-0572) does not wait for this task. If T-0572 has merged when this piece is drawn or changed, give it a volume-scaled figure marked `~` in `release/print/print-plan.md` and say in the finding that the next `print slice` run takes it over; it is a bench print for B-002, not a piece of the wall.

Note from R-20270101-0640-synthesizer (2027-01-01, from T-0589's review): B-002 step 18 describes the head on `main` (level clip). T-0600 (#856) may slope the clip and T-0606 then rewrites step 18. Where this task has B-002 refuse older head pieces, also say that the rig's head is printed only from files made after T-0600 and T-0606 have merged, so it is not printed twice.
