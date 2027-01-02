---
id: T-0414
title: Write the assembly guide's steps for the air tubes and for the pump's, the valve's and the regulator's wires
lane: docs
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0399, T-0400, T-0602, T-0625]
needs: bench:B-002
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0414.md]
claimed_by:
---

## Goal

A builder joins the pump, the valve, the tee and the sensor with tube, and `W06`, `W07` and `W08` to the board. Chapters 4 and 6 leave both as `OPEN`s today.

## Context

- `lanes/docs/findings/T-0399.md`, Proposed next tasks; the `OPEN`s at the end of chapter 4 and in chapter 6; ICD-02 section 8 (`W06` to `W08`, "Plus and minus at the board")
- B-002 step 1: the size of the openings, the plugs, the wires' lengths, whether the valve has a plus
- Chapters 4 to 6 are at STYLE.md's 12 steps, so this is a chapter of its own: renumber by script, and only before the first build

## Acceptance criteria

- [ ] Steps lay every fixed tube, with its length and which end goes where; a size that needs a part the register lacks goes to `mech` and `bom` in Impacts.
- [ ] Steps join `W06` to `W08`, each with a check of plus and minus where it matters; the regulator goes back between its corners afterwards.
- [ ] The two `OPEN`s are gone; `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The tube and the wires in the cable chains.

Created by R-20261224-1021-reviewer (2026-12-24) from review of T-0399 (#507).

## Amendment (R-20261225-0116-reviewer, 2026-12-25)

From T-0427 (merged, #547): chapter 8 is at 12 steps, and its steps 8.10 to 8.12 bring the Pi's cord in. If this task makes a new chapter and renumbers, move those three to just after step 5.8, where only the
24 V pair lies in the notch; the text about wires already lying there goes then.

From T-0428 (merged, #550): the assembly guide's upper level is chapter 16 (was 15; its top segments are steps 16.10 and 16.11, the lift stop 16.5), the input/output bin's switches and trays are chapter 15, and the
photo station is chapter 17 (was 16). Chapters 0 to 14 and 18 to 22 keep their numbers.

## Amendment (R-20261225-0842-reviewer, 2026-12-25)

From T-0424 (merged, #566): the assembly guide has two new chapters, 14 (cable chains) and 15 (the cables at the board, the run by hand), so its chapters 14 to 22 are now 16 to 24; a step keeps its own number
(21.1 is 23.1, 16.5 is 18.5). Chapters 0 to 13 stand. This comes on top of every assembly guide number written above. Table: `lanes/docs/findings/T-0424.md`.

## Amendment (R-20261225-1719-reviewer, 2026-12-25)

From T-0450 (#578; `lanes/docs/findings/T-0450.md`): chapters 14 and 15 of the assembly guide are both at the limit of 12 steps, so the tube's steps need a chapter of their own or another place. The tube goes
into the tee in step 15.9 (was 15.4), and old 14.8 to 14.12 are 15.1 to 15.5.

## Amendment (T-0461, 2026-12-26)

T-0461 (#598) put two chapters into the assembly guide, 9 (the board's firmware) and 10 (the Pi's first start), so its chapters 9 to 24 are now **11 to 26**; a step keeps
its own number (14.4 is 16.4); table in `lanes/docs/findings/T-0461.md`. Any number above follows an older numbering. Chapters 14 and 15 named above are 16 and 17, and the tube goes into the tee in step 17.9. Chapters 9 and 10 have 24 V on the board with `W07` and `W08`
still open: if the valve and the regulator are joined before them, their warnings change.

## Amendment (T-0476, 2026-12-27)

T-0476 (#637) moved the assembly guide's photo station before the upper level, because the input/output bin closes it from above: **the photo station is chapter 20 (was 21), the upper
level chapter 21 (was 20; 20.11 is 21.11)**, and seven steps came in at the head of chapter 18, so its steps 18.1 to 18.5 are 18.8 to 18.12. All other chapters keep their numbers. The regulator's output wires (`W09`) are on since step 18.2; `W08` is still to join, and chapter 26 waits on it and on the look at the lights.

## Amendment (R-20261230-1158-reviewer, 2026-12-30)

From T-0556 (merged, #785): the pump has five wires, and the way round matters. `Vm` goes to plus, `GND` to minus, `FG` and `NC` are each insulated and joined to nothing, and `PWM` goes where B-002 step 3 found (A, B or C), always on the
pump's own wires and never on a ground of the board. ICD-02 section 8, "The pump's five wires", is the text to follow; the step tells the reader to go by the label's words, not by colours.

## Amendment (R-20261230-1704-synthesizer, 2026-12-30)

From T-0562 (merged, #793): the board deck's two ribs beside the valve are open where the tubes pass, so both tubes are laid into those openings from above. T-0555's "each fitting ends with a flat of its nut level with the valve's underside" no longer applies: a shallow pocket lies under each nut and it may stop at any angle. From T-0541 (#777): the valve stands on two screws (F-029) driven up from below; step 4.2 already says so.

## Amendment (R-20270101-0303-reviewer, 2027-01-01)

From T-0560 (#854): the page shows `W08` from the board's FAN1 by the floor wire lane to the regulator's left end and `W09` from its right end to the two lever connectors. The cut length of `W08`'s 18 AWG pair comes from T-0602, which this task waits for now.

**Note (T-0613, 2027-01-01): the assembly guide was numbered anew.** Chapter 18 is the home switch, the screen and the lift tower's first segment. Old 18.1 to 18.8 are 19.1 to 19.8, old 18.9 and
18.10 are 18.1 and 18.2, old 18.11 is 18.8, old 18.12 is 19.9; old chapters 19 to 26 are 20 to 27, step for step. This comes on top of every assembly number written above; the user manual's numbers stand.

**Note (T-0614, 2027-01-02): the assembly guide was numbered anew once more.** Chapter 19 is new (window panes and cover magnets, at the bench); chapters 19 to 27 as T-0613 left them are 20 to 28, step for step.
This comes on top of every assembly number written above; the user manual's numbers stand, but in its chapter 18: 18.1 to 18.7 are 18.2 to 18.8, and 18.8 and 18.9 are one step, 18.9.

From T-0602 (#903): cut `W08`'s red and black 18 AWG 800 mm each (ICD-02 section 7). The two 221-412s stay in base 2 and only the pair goes through the port; about 490 mm is over as drawn `[derived from assumed]`, tied up clear of the floor wire lane.

## Amendment (R-20270102-1201-reviewer, 2027-01-02)

From T-0604 (#911; `lanes/demo/findings/T-0604.md`): the page now draws `W06` from E0's front along base 2's front wall to the pump's motor end, and `W07` from FAN0 over the motor cables' coil and the sensor's
tube to the valve. The table in chapter 6 still gives the valve red and black 18 AWG; ICD-02 section 8 has its own 26 AWG leads: put that right in this task. T-0625 settles where the valve's spare wire lies.
