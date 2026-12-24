---
id: T-0375
title: Write chapter 5's remaining steps: the beam, reach rail, belt and pick head, then the lift nut, the screw and the mast cap
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0292, T-0365, T-0374]
needs: none
outputs: [release/guide/ASSEMBLY.md, release/guide/STYLE.md, lanes/docs/findings/T-0375.md]
claimed_by: R-20261224-0127-worker-T-0375
---

## Goal

Chapter 5 of the assembly guide has no `OPEN` line left for the reach, the pick head or what stands on the mast, and it handles the root block as T-0365 draws it.

## Context

- `release/guide/ASSEMBLY.md` chapter 5: the `OPEN` after step 5.9 (pulley, beam, rail on its shim, pins and bearings, belt, pick head) and the one after 5.12
  (lift nut, lift screw, mast cap); `lanes/docs/findings/T-0292.md` (tag rule, one line a chapter)
- ADR-0016 Amendment 3 C6, C7 (item 8's corrected order) and C8 "The arm"; findings T-0164, T-0168, T-0060, T-0357, T-0365, T-0374
- At most 12 steps a chapter (`STYLE.md` rule 4) and chapter 5 has 12: split it, or move the reach and pick head to a chapter of their own

## Acceptance criteria

- [ ] Both `OPEN` lines are replaced by steps in `STYLE.md`'s form, each with its Check, on the bench where the order allows.
- [ ] The root block (P-028) prints on its **cap side** with a brim; step 5.1 clears the supports T-0365 names, and the parts table has no lift nut arm of its own.
- [ ] The nut goes on the arm with its four screws a turn loose, the carriage is wound up and down once on the lift screw, and the screws are tightened from
      below with the lift high. The tower-side M4 stays last after the eccentric spacers (step 5.12).
- [ ] Step 4.4 says how high the coupler stands, from T-0374, and its `OPEN` goes. Step 5.8 follows C7 item 1 as T-0374 leaves it.
- [ ] Thread locker carries the ID T-0350 gave it, if that has merged; the tool table and the generated order page agree (`build_bom.py --check`).
- [ ] `check_guides.py` passes and the release check's count of assumption tags stays within its limit. If the steps run past one session, split the task.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The cables (chapter 10); the lift's home switch steps (T-0301); pictures.

Created by R-20261223-1412-reviewer (2026-12-23) from review of T-0292 (#453); takes over the last amendment of T-0292.

## Amendment (R-20261223-1711-reviewer, 2026-12-23)

From T-0374 (#462; ADR-0016 C7 items 1 and 7, C8 "The coupler, the shaft and the lift screw's end"; `lanes/mech/findings/T-0374.md`, Impacts: docs):

- [ ] Steps before 4.4 cut the lift motor's shaft to 15.5 mm from the motor's face and file its flat on to 1 mm over the ring, with C8's way of holding it and the ring taped.
      The step says the motor cannot be returned afterwards. A vice joins the tool table.
- [ ] Step 4.4: one Magic card between ring and coupler while the lower set screws are tightened, then pulled out; Check: the top is 27.3 mm over the motor's face, 27.5 at most.
- [ ] The lift screw's cut is 175 mm, not 182, in the cutting table and `release/guide/STYLE.md` line 22 (added to this task's outputs); it stands on the shaft's end.
- [ ] Step 5.8: the screwdriver is held by its bare steel shank, not "with two fingers".

## Amendment (R-20261223-1910-reviewer, 2026-12-23)

From T-0358 (#472; ADR-0016 C8; `lanes/mech/findings/T-0358.md`, Impacts: docs):

- [ ] The root block's two M3s each get an M3 washer (F-022) under the head, in the step that screws the block to the lift plate and in its parts line.
- [ ] After a lift stall the guide (or the manual, if that is where jams are) says: check the lift screw still stands on the motor's shaft, then calibrate again.

## Amendment (R-20261223-2303-reviewer, 2026-12-23)

From T-0365 (#478, merged; `lanes/cad/findings/T-0365.md`, Impacts: docs; `PRINT_NOTE` in `cad/parts/beam_root.py`). The parts table, chapter 5's parts line and step 5.5 already have
the arm and the washers:

- [ ] Step 5.1 is wrong for the block as it now prints: the two grooves hold no support and the hook needs no filing. The supports to clear are under the two columns and
      under the Z home cradle's ear. It also says that the cap-side face must be flat, free of the brim and the first layer's squash, because the reach motor mount bolts to it.
