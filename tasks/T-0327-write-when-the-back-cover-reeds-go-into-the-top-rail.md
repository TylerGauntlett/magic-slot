---
id: T-0327
title: Write when the three back-cover reeds and their wires go into the top rail
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0308]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0327.md]
claimed_by: R-20261223-0312-worker-T-0327
---

## Goal

Chapter 11 of the assembly guide carries an `OPEN`: three reed sensors sit in the top rail's back slot, and no step puts them
there. When T-0308 has drawn their holder, the guide says when each goes in and how its wires leave.

## Context

- `lanes/cad/findings/T-0308.md` (once merged), `lanes/docs/findings/T-0296.md`; `release/guide/ASSEMBLY.md` steps 11.1 to 11.8
- ICD-02 section 6 ("Places"); T-0309 for where the wires go in the bases

## Acceptance criteria

- [ ] The `OPEN` on the back slot's sensors is replaced by a step, or a line in steps 11.1 to 11.3, with its Check and If not, placed so
      that the keepers and the glue do not close the way in; chapter 11 stays within STYLE.md's step limit.
- [ ] The parts table and the chapter's parts line list the holder and the reeds.
- [ ] `check_guides.py`, `release checks` and `guide pages` pass; every number that matters carries an evidence tag.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Wiring at the board (chapter 10)

Created by R-20261222-1912-reviewer (2026-12-22) from T-0296's review.

## Amendment (R-20261223-0219-reviewer, 2026-12-23)

- [ ] **From T-0328 (#419):** chapter 11 has the pad screw's setting step between 11.8 and 11.9, and the screw (F-007, M2 x 5) is started before 11.7,
      its tip level with the pad's face. Without this step the top rail's tower end is as loose as before. The four steps to start from, and why the
      mast must stand in the second bin column meanwhile, are in `lanes/cad/findings/T-0328.md`, "The step, for the guide". The step has its Check and
      If not, says that the lids and back covers are still off, and covers the case where the paper does not go in.
- [ ] The tool table names the 1.5 mm hex key and the paper strip; chapter 11's opening line on the socket's 0.5 mm of room names the screw.
