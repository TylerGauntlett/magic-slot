---
id: T-0385
title: Bring the cover sensors' wires in the assembly guide to the plug at each post's foot
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0362]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0385.md]
claimed_by: R-20261224-0347-worker-T-0385
---

## Goal

Chapter 10 of the assembly guide cuts a bin column's L and R as unbroken wires from the sensor to the joint. Since T-0362 a small
2-pin plug at each post's foot divides them, so the lengths, the solder steps and the order are out of date.

## Context

- ICD-02 section 6, rows "Wire", "Order at a joint frame", "At the post's foot"; `lanes/elec/findings/T-0362.md` (Impacts: docs)
- `release/guide/ASSEMBLY.md`: the wire table and steps 10.2 to 10.12, the steps in chapter 12 that lay the wires in the base, and every
  `OPEN` naming T-0362
- T-0378 also edits chapter 10 and may renumber chapters: merge `main` first and work on its result if it has merged

## Acceptance criteria

- [ ] The wire table has each column's L and R in two pieces, with the lengths of ICD-02 section 6 and `cable_runs.py`; Link, T and C are as T-0362
      says; the lead (Molex 2181130204) is on the parts and cutting lists with where it is cut.
- [ ] Steps solder and tape or sleeve both halves at the bench, and solder T and C to contact and sensor before their base goes in.
- [ ] A step joins the plug from behind after the post is on and before the back cover, with a Check and an If not (a plug left apart reads "open").
- [ ] What T-0309 has not drawn (the pocket and the bases' channels) stays an `OPEN` naming it; the guide invents none.
- [ ] `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The user manual (T-0363); the switches and the power run (T-0378)

Created by R-20261223-1808-reviewer (2026-12-23) from review of T-0362 (#470).

## Amendment (R-20261224-0227-reviewer, 2026-12-24)

T-0375 (#487) renumbered the assembly guide: old chapters 6 to 13 are 11 to 18 (a step keeps its own number, 10.5 is 15.5), old 4 and 5 are 4 to 10; table in
`lanes/docs/findings/T-0375.md`. Steps 10.2 to 10.12 are 15.2 to 15.12, and chapter 12 is 17.
