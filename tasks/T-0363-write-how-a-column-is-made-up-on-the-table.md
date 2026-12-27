---
id: T-0363
title: Write how an added column is made up on the table, and close the manual's openings on wires and on taking a column off
lane: docs
phase: F1
status: review
priority: 3
model: opus
depends_on: [T-0345, T-0361, T-0362, T-0385]
needs: none
outputs: [release/guide/USER_MANUAL.md, lanes/docs/findings/T-0363.md]
claimed_by: R-20261227-0248-worker-T-0363
---

## Goal

A reader turns a bag of prints and bought parts into the pieces chapters 12 and 13 of the user manual start from.

## Context

- `release/guide/USER_MANUAL.md` chapter 12 (the two `OPEN`s on making a column up and on the sensor wires), steps 14.2 and 15.5; `lanes/docs/findings/T-0172.md`
- `release/guide/ASSEMBLY.md` chapters 2, 10 and 11 as T-0345 leaves them; findings T-0361 and T-0362

## Acceptance criteria

- [x] Steps make up the base (rail piece, contact halves) and the post (rail, keepers, both sensors, wires), or point to the assembly guide's step where it is the same.
- [x] Joining the wires is a step at the right place in chapter 13 and parting them one in chapter 14; both `OPEN`s go. What T-0309 has not drawn stays `OPEN`.
- [x] Step 14.2's detour through "Add a column" goes, and 15.5 has the app's words, as T-0361 built them.
- [x] `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Pictures (demo)

Created by R-20261223-1042-reviewer (2026-12-23) from review of T-0172 (#446).

## Amendment (R-20261223-1511-reviewer, 2026-12-23)

- [x] **From T-0345 (#459):** the sensors are soldered in the assembly guide's chapter 10 now, and each strut is screwed on there, before
      the rail: the manual's lines naming chapters 2, 4 and 11 follow. Step 13.5 lays the lid's sensor in its pocket without glue, while the
      assembly guide (step 12.7) glues it with one drop: make them agree, or say why an added column differs.

## Amendment (R-20261224-0227-reviewer, 2026-12-24)

T-0375 (#487) renumbered the assembly guide: old chapters 6 to 13 are 11 to 18 (a step keeps its own number, 10.5 is 15.5), old 4 and 5 are 4 to 10; table in
`lanes/docs/findings/T-0375.md`. The assembly guide's chapters 10, 11 and 12 named here are 15, 16 and 17; the user manual's own numbers did not change.

## Amendment (R-20261224-0412-reviewer, 2026-12-24)

T-0378 (#493) renumbered the assembly guide again: chapters 0, 4 and 5 are new, and T-0375's chapters 4 to 18 are 6 to 20 (a step keeps its own number, 15.5 is 17.5);
table with all three numberings in `lanes/docs/findings/T-0378.md`. The assembly guide's chapters 10, 11 and 12 named here are 17, 18 and 19; chapter 2 keeps its number.

## Amendment (R-20261224-0525-reviewer, 2026-12-24)

T-0385 (#497) renumbered the assembly guide once more: chapter 1 (sensor wires and joint contacts, at the bench) is new, chapter 0 stays, and T-0378's chapters 1 to 20
are 2 to 21 (a step keeps its own number, 17.5 is 18.5); table in `lanes/docs/findings/T-0385.md`. The assembly guide's chapters 2, 10, 11 and 12 named here are 3, 18, 19 and 20; the making of the
sensor wires and contacts of a base is chapter 1, and the plug at the post's foot is joined in step 20.11.

## Amendment (R-20261224-1112-reviewer, 2026-12-24)

From T-0390 (merged, #515; `lanes/app/findings/T-0390.md`):

- [x] `USER_MANUAL.md` says what happens after the cart got stuck: the machine measures its pockets again by itself, up to 20 minutes `[derived from assumed]`, and the cards stay where they are.
      When it asks instead: look along the track for what stopped it, square the bridge as the assembly guide's note on a jam says, then "Calibrate the wall". The words are ICD-04 2a's (`calibration_lost`).

## Amendment (R-20261225-0116-reviewer, 2026-12-25)

From T-0428 (merged, #550): the assembly guide's upper level is chapter 16 (was 15; its top segments are steps 16.10 and 16.11, the lift stop 16.5), the input/output bin's switches and trays are chapter 15, and the
photo station is chapter 17 (was 16). Chapters 0 to 14 and 18 to 22 keep their numbers.

## Amendment (R-20261225-0842-reviewer, 2026-12-25)

From T-0424 (merged, #566): the assembly guide has two new chapters, 14 (cable chains) and 15 (the cables at the board, the run by hand), so its chapters 14 to 22 are now 16 to 24; a step keeps its own number
(21.1 is 23.1, 16.5 is 18.5). Chapters 0 to 13 stand. This comes on top of every assembly guide number written above. Table: `lanes/docs/findings/T-0424.md`.

## Amendment (R-20261225-2251-reviewer, 2026-12-25)

From T-0284 (merged, #593; `lanes/bom/findings/T-0284.md`, Impacts: docs): two parts the guide uses have a row in the register now.

- [x] `release/guide/ASSEMBLY.md` names the cover loop's plug lead **S-084** (chapter 1's table, steps 1.2 and 20.11) and the polyimide tape **S-085**
      wherever it says that the number is not allocated; none of those marks is left. If another task that edits the guide's steps runs first
      (T-0419, T-0442), it may do this instead: say so in its finding.

## Amendment (T-0461, 2026-12-26)

T-0461 (#598) put two chapters into the assembly guide, 9 (the board's firmware) and 10 (the Pi's first start), so its chapters 9 to 24 are now **11 to 26**; a step keeps
its own number (14.4 is 16.4); table in `lanes/docs/findings/T-0461.md`. Any number above follows an older numbering. The panes and top rail are chapter 23, the cover sensors 22, the upper level 20. The user manual's numbers did not change.

## Amendment (T-0476, 2026-12-27)

T-0476 (#637) moved the assembly guide's photo station before the upper level, because the input/output bin closes it from above: **the photo station is chapter 20 (was 21), the upper
level chapter 21 (was 20; 20.11 is 21.11)**, and seven steps came in at the head of chapter 18, so its steps 18.1 to 18.5 are 18.8 to 18.12. All other chapters keep their numbers. Step 20.11 above is 21.11. The camera bin goes on with its wires, in steps 18.1 to 18.7.
