---
id: T-0442
title: Write the steps that fit and set the reach's home switch
lane: docs
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0417]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0442.md]
claimed_by: R-20261227-2246-worker-T-0442
---

## Goal

A builder fits the reach's home switch on the root block and sets it on the bench, before the reach goes into the machine. The guide builds the reach in chapter 12 and says nothing of this switch.

## Context

- `lanes/mech/findings/T-0417.md` (Impacts: docs); ADR-0016 Amendment 4 D6, "How it is set": the switch screws' own 1.5 mm hex key is the gauge
- `release/guide/ASSEMBLY.md` chapter 0 (lugs, tape, wire lengths), chapter 12 and the tool table
- T-0419 writes the lift's home switch, which stands right behind this one on the same block. Whichever task comes second checks that the first one's screws can still be reached

## Acceptance criteria

- [ ] The switch is fitted with 2 × F-008 from the front and 2 × F-009 in the grooves behind, its wires soldered and taped first, after the beam's edge is level with the column; each step has its Check and If not.
- [ ] It is set with the 1.5 mm key as D6 says, with the two checks (pressed on the stop, let go 5 mm forward). The guide says to try the setting again if the beam is squared again later.
- [ ] The tool table's hex key row and the parts lists name the steps; the counts of F-008 and F-009 agree with `release/bom/bom.csv`.
- [ ] `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The lift's home switch (T-0419). Any change to a part.

Created by R-20261224-2209-reviewer (2026-12-24) from review of T-0417 (#535).

## Amendment (R-20261225-0116-reviewer, 2026-12-25)

From T-0428 (merged, #550): the assembly guide's upper level is chapter 16 (was 15; its top segments are steps 16.10 and 16.11, the lift stop 16.5), the input/output bin's switches and trays are chapter 15, and the
photo station is chapter 17 (was 16). Chapters 0 to 14 and 18 to 22 keep their numbers.

## Amendment (R-20261225-0842-reviewer, 2026-12-25)

From T-0424 (merged, #566): the assembly guide has two new chapters, 14 (cable chains) and 15 (the cables at the board, the run by hand), so its chapters 14 to 22 are now 16 to 24; a step keeps its own number
(21.1 is 23.1, 16.5 is 18.5). Chapters 0 to 13 stand. This comes on top of every assembly guide number written above. Table: `lanes/docs/findings/T-0424.md`.
Since step 14.4 this switch hangs at the beam's rear end on 400 mm of its pair, already led through both chains: say how it is fitted from there, or move its fitting before chapter 14, and close its part of chapter 14's `OPEN`.

## Amendment (R-20261225-1719-reviewer, 2026-12-25)

From T-0450 (#578; `lanes/docs/findings/T-0450.md`): in chapter 14, steps 14.6 to 14.8, 14.10 and 14.11 are new, old 14.6 and 14.7 are 14.9 and 14.12, old 14.8 to 14.12 are 15.1 to 15.5, and old 15.1 to 15.7
are 15.6 to 15.12. The switch no longer hangs: it is taped on top of the beam (step 14.8), its pair tied at the root block's corner with about 120 mm or more to spare. Both chapters are at the limit of 12 steps.

## Amendment (T-0461, 2026-12-26)

T-0461 (#598) put two chapters into the assembly guide, 9 (the board's firmware) and 10 (the Pi's first start), so its chapters 9 to 24 are now **11 to 26**; a step keeps
its own number (14.4 is 16.4); table in `lanes/docs/findings/T-0461.md`. Any number above follows an older numbering. The reach is built in chapter 14, and this switch is taped on the beam in step 16.8.

## Amendment (T-0476, 2026-12-27)

T-0476 (#637) moved the assembly guide's photo station before the upper level, because the input/output bin closes it from above: **the photo station is chapter 20 (was 21), the upper
level chapter 21 (was 20; 20.11 is 21.11)**, and seven steps came in at the head of chapter 18, so its steps 18.1 to 18.5 are 18.8 to 18.12. All other chapters keep their numbers.

## Amendment (R-20261227-2006-reviewer, 2026-12-27)

From T-0419 (merged, #668; `lanes/docs/findings/T-0419.md`): the lift's switch is picked in step 0.4 (so old 0.4 to 0.11 are **0.5 to 0.12**), fitted on the bare root block in steps 12.11 and 12.12, and set in chapter 25.
`W11`'s switch is still taped to the beam (step 16.8), and chapter 16's `OPEN` names this task alone. Chapter 14 is at the limit of 12 steps: join a step there or find another place.

- [ ] The lift switch's screws and its front wire, which comes round the ear's front end 1.8 mm behind this switch's web, are still reached and not pinched once this switch and its two wires are in.
