---
id: T-0419
title: Write the steps that fit and set the lift's home switch
lane: docs
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0418]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0419.md]
claimed_by: R-20261227-1807-worker-T-0419
---

## Goal

A builder fits the lift's home switch and sets it before the lift stop is set to it. Chapter 21 of the assembly guide has the stop's steps and an `OPEN` where the switch's belong.

## Context

- `lanes/cad/findings/T-0418.md` (which tool, from where, against which face); ADR-0016 Amendment 4 D4
- `release/guide/ASSEMBLY.md` chapter 21, the chapter that builds the root block, and the tool table's row on feeler gauges
- The switch used here is the one of the four whose lever trips highest (finding T-0228)

## Acceptance criteria

- [ ] The switch is fitted where the root block is built and set before step 21.1, each step with its Check and If not; chapter 21's `OPEN` on it goes.
- [ ] The guide says which of the four switches to use and how to find it.
- [ ] The tool table's feeler row names the steps; no step sends the reader ahead to a chapter not yet built.
- [ ] `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The tray switches' setting (chapter 17). Any change to a part.

Created by R-20261224-1112-reviewer (2026-12-24) from review of T-0301 (#517).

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

## Amendment (R-20261225-1946-reviewer, 2026-12-25)

- [ ] From T-0240 (#585; `lanes/elec/findings/T-0240.md`): the board prints `ZM` beside the lift motor's socket, not `ZAM`. The cable's label stays `W04 ZAM`; the text that sends the builder to the socket says that
      it is the one printed `ZM`: chapter 15's step that plugs in the motors (its Picture and Way round lines), `release/guide/SETUP.md` and the socket name that `release/firmware/check-motors.py` prints.

- [ ] From T-0247 (#586; `lanes/mech/findings/T-0247.md`, "What was wrong elsewhere"; ICD-01 sections 4 and 5): chapter 23 rolls the cart in **with the tower's lid on**, and the lid comes off after that (steps 23.1
      and 23.2 change places). Step 23.3's "If not" is wrong for a tower that stands lower than the first column: a click with the stop fully up means just that, so the stop stays at its top and is tightened there.
      A click while the cart rolls in means the tower stands about 1 mm low: reseat its pieces. T-0460 draws the deeper lead-ins this move needs.

## Amendment (R-20261226-0031-reviewer, 2026-12-26)

- [ ] From T-0460 (#590; `lanes/cad/findings/T-0460.md`; ICD-01 section 5, "The lift's stop in the tower"): step 23.3's "or not at all": if the switch does not click with the stop at the bottom of its slots, the tower
      stands high; hold the stop down there and tighten. The deeper lead-ins that the move with the tower's lid on needs are drawn.

## Amendment (T-0461, 2026-12-26)

T-0461 (#598) put two chapters into the assembly guide, 9 (the board's firmware) and 10 (the Pi's first start), so its chapters 9 to 24 are now **11 to 26**; a step keeps
its own number (14.4 is 16.4); table in `lanes/docs/findings/T-0461.md`. Any number above follows an older numbering. The lift stop's chapter is 25 (step 23.3 is 25.3; its `OPEN` on hearing the click is gone), the cable chains are 16 and 17, and the motors are plugged in at step 17.8.

## Amendment (T-0476, 2026-12-27)

T-0476 (#637) moved the assembly guide's photo station before the upper level, because the input/output bin closes it from above: **the photo station is chapter 20 (was 21), the upper
level chapter 21 (was 20; 20.11 is 21.11)**, and seven steps came in at the head of chapter 18, so its steps 18.1 to 18.5 are 18.8 to 18.12. All other chapters keep their numbers.
