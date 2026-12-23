---
id: T-0363
title: Write how an added column is made up on the table, and close the manual's openings on wires and on taking a column off
lane: docs
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0345, T-0361, T-0362, T-0385]
needs: none
outputs: [release/guide/USER_MANUAL.md, lanes/docs/findings/T-0363.md]
claimed_by:
---

## Goal

A reader turns a bag of prints and bought parts into the pieces chapters 12 and 13 of the user manual start from.

## Context

- `release/guide/USER_MANUAL.md` chapter 12 (the two `OPEN`s on making a column up and on the sensor wires), steps 14.2 and 15.5; `lanes/docs/findings/T-0172.md`
- `release/guide/ASSEMBLY.md` chapters 2, 10 and 11 as T-0345 leaves them; findings T-0361 and T-0362

## Acceptance criteria

- [ ] Steps make up the base (rail piece, contact halves) and the post (rail, keepers, both sensors, wires), or point to the assembly guide's step where it is the same.
- [ ] Joining the wires is a step at the right place in chapter 13 and parting them one in chapter 14; both `OPEN`s go. What T-0309 has not drawn stays `OPEN`.
- [ ] Step 14.2's detour through "Add a column" goes, and 15.5 has the app's words, as T-0361 built them.
- [ ] `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Pictures (demo)

Created by R-20261223-1042-reviewer (2026-12-23) from review of T-0172 (#446).

## Amendment (R-20261223-1511-reviewer, 2026-12-23)

- [ ] **From T-0345 (#459):** the sensors are soldered in the assembly guide's chapter 10 now, and each strut is screwed on there, before
      the rail: the manual's lines naming chapters 2, 4 and 11 follow. Step 13.5 lays the lid's sensor in its pocket without glue, while the
      assembly guide (step 12.7) glues it with one drop: make them agree, or say why an added column differs.
