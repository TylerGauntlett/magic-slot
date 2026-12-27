---
id: T-0393
title: Hold the room for the home switch's setting strip in CI, and correct how ICD-01 says the switch is set
lane: mech
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0380]
needs: none
outputs: [lanes/mech/section_check.py, docs/interfaces/ICD-01-mechanical.md, lanes/mech/findings/T-0393.md]
claimed_by: R-20261227-1259-worker-T-0393
---

## Goal

A later change to the cart bridge, the root block or the switch's stem cannot close the gap the assembly guide's step 11.2 needs without a red check.

## Context

- `lanes/docs/findings/T-0380.md`, Evidence rows 1, 2 and 4 (a one-off CAD intersection, held by no check) and Impacts, `mech`
- `lanes/mech/section_check.py`, block "T-0373"; `cad/parts/_xhome.py` `check()`; ICD-01 section 6, X home row

## Acceptance criteria

- [ ] A check CI runs fails when a 10 mm wide card strip no longer stands between the cart plate's edge and the nib, behind the lever, clear of the
      bridge and of the root block with the lift at its lowest; a planted change shows it red.
- [ ] The same for the hex driver's way to both screws, or the finding says why it cannot be held.
- [ ] ICD-01 section 6's X home row says what the switch is set with: a strip of card at most as wide as the room allows, behind the lever and not over it.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The guide's steps; any change to a drawn part.

Created by R-20261224-0319-reviewer (2026-12-24) from review of T-0380 (#491).

## Amendment (R-20261224-0412-reviewer, 2026-12-24)

T-0378 (#493) renumbered the assembly guide again: chapters 0, 4 and 5 are new, and T-0375's chapters 4 to 18 are 6 to 20 (a step keeps its own number, 15.5 is 17.5);
table with all three numberings in `lanes/docs/findings/T-0378.md`. Step 11.2 named here is 13.2.

## Amendment (R-20261224-0525-reviewer, 2026-12-24)

T-0385 (#497) renumbered the assembly guide once more: chapter 1 (sensor wires and joint contacts, at the bench) is new, chapter 0 stays, and T-0378's chapters 1 to 20
are 2 to 21 (a step keeps its own number, 17.5 is 18.5); table in `lanes/docs/findings/T-0385.md`.

## Amendment (R-20261224-1219-reviewer, 2026-12-24)

- [ ] **From T-0406 (#511):** `lanes/mech/section_check.py`'s cable loops follow the drawing (`cad/parts/_loops.py`): `LOOP_FIX_X` 416 (was 425), `BEND_R["z"]` 15 (was 20) and the track chain
      17.4 mm wide (was 17). The chain rule for the mast loop then compares with the 7 × 7 mm chain's own R15, not with S-039's R18. `base_layout.py` still passes.

## Amendment (T-0461, 2026-12-26)

T-0461 (#598) put two chapters into the assembly guide, 9 (the board's firmware) and 10 (the Pi's first start), so its chapters 9 to 24 are now **11 to 26**; a step keeps
its own number (14.4 is 16.4); table in `lanes/docs/findings/T-0461.md`. Any number above follows an older numbering. The home switch is set in steps 18.2 and 18.3.

## Amendment (R-20261226-2018-reviewer, 2026-12-26)

- [ ] **From T-0471 (#617):** ICD-01 section 4 names TH-P16 as it now is: 1.2 mm on any machine, up to 1.5 only where every level's offset is under 0.9 mm. Two places: the
      tolerance paragraph ("hangs more than 1.5 mm below the lip plane") and the "Travel height on every level" row ("TH-P16 passes up to 1.5"). Both
      say which face is meant: TH-P16 reads to the card's **underside**, so the row's 1.07 is 1.37 there, and the paragraph's 1.5 is 1.8
      (`lanes/qa/held_card_hang.py`, finding `lanes/qa/findings/T-0471.md`). No figure of the budget changes.

## Amendment (T-0476, 2026-12-27)

T-0476 (#637) moved the assembly guide's photo station before the upper level, because the input/output bin closes it from above: **the photo station is chapter 20 (was 21), the upper
level chapter 21 (was 20; 20.11 is 21.11)**, and seven steps came in at the head of chapter 18, so its steps 18.1 to 18.5 are 18.8 to 18.12. All other chapters keep their numbers. The home switch is set in steps 18.9 and 18.10.
