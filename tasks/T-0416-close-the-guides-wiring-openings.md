---
id: T-0416
title: Close the assembly guide's wiring openings: taped lugs, the power terminal's screws, the fan leads' plus, the tray joins and the loop's new lengths
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0399, T-0400]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0416.md]
claimed_by: R-20261224-1342-worker-T-0416
---

## Goal

The guide says what ICD-02 now says. Until then it names marks the board does not print (`POWER IN`, + and −), and cuts wires to lengths that have changed.

## Context

- `lanes/elec/findings/T-0400.md`, Impacts (docs): the text for each `OPEN` is there; ICD-02 sections 6, 7 and 8 ("Plus and minus at the board", "The five-pin lead", "The switches' lugs")
- `release/guide/ASSEMBLY.md` chapters 0, 1, 5, 6, 14 and 15; the finding's step numbers may have moved, so find the steps by their text
- If T-0415 is not merged, the tray wires' way out of the bin stays an `OPEN` that names it

## Acceptance criteria

- [ ] Chapter 0: each used lug gets two turns of polyimide tape and is measured again; the wire table and the cutting plan have the trays' two halves (eight pieces of 3 m). Chapter 1: BL 300 mm, BR 100 mm and the bridges.
- [ ] The power step names the rear and the front screw, says that the board prints only `POWER`, and gives the meter check with the adapter unplugged. No step names a mark the board does not print.
- [ ] The fan leads' plus is found by the printed + and labelled, not by colour.
- [ ] The tray wires are joined in the lift tower, in the order the finding gives.
- [ ] No chapter passes STYLE.md's 12 steps; tools and parts lists follow; `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Joining `W06` to `W08` (T-0414); changing a wire or a part.

Created by R-20261224-1021-reviewer (2026-12-24) from review of T-0400 (#512).

## Amendment (R-20261224-1112-reviewer, 2026-12-24)

From T-0301 (merged, #517; `lanes/docs/findings/T-0301.md`):

- [ ] Steps 8.6 to 8.8 (the board's first power) name `POWER IN` too. They say `POWER`, and tell the two screws apart as ICD-02 section 8 does: the rear one is plus, the front one minus.
- T-0301 made old steps 15.5 and 15.6 into 15.6 and 15.7, and the last check is chapter 22.
