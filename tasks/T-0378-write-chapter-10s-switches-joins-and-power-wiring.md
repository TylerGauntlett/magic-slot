---
id: T-0378
title: Write the rest of chapter 10 of the assembly guide: the switches' wiring, the lever joins and the power run, in chapters of their own
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0345, T-0375]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0378.md]
claimed_by: R-20261224-0318-worker-T-0378
---

## Goal

A reader wires the machine from the guide. Chapter 10 of `release/guide/ASSEMBLY.md` has steps for the cover sensors only and is at
STYLE.md's 12-step limit; its `OPEN`s on the wiring, the switches and the joins say what is decided but give no steps.

## Context

- `lanes/docs/findings/T-0345.md`, "Proposed next tasks"; chapter 10's `OPEN`s in `release/guide/ASSEMBLY.md`
- ICD-02 sections 2, 3, 7 and 8 (W01 to W23); ADR-0019 decisions 2, 8 and 11, sections 3 and 6

## Acceptance criteria

- [ ] The switches' lugs are soldered as steps (which lug is which on the D2F, from its datasheet), each with a meter check of its rest state.
- [ ] The lever joins and the jack, fuse and power run are steps; the +24 V check comes before the board is connected.
- [ ] Each chapter stays within STYLE.md's step limit. If chapters are renumbered, every reference to them in `release/`, `human/` and the pictures' names follows.
- [ ] What is not drawn or decided stays an `OPEN` with its task (T-0309, T-0362, T-0197); the guide invents none.
- [ ] `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The cover sensors (T-0345); the first-power check of chapter 13 (T-0301)

Created by R-20261223-1511-reviewer (2026-12-23) from review of T-0345 (#459).

## Amendment (R-20261224-0227-reviewer, 2026-12-24)

T-0375 (#487) renumbered the assembly guide: old chapters 6 to 13 are 11 to 18 (a step keeps its own number, 10.5 is 15.5), old 4 and 5 are 4 to 10; table in
`lanes/docs/findings/T-0375.md`. "Chapter 10" here is chapter 15. Steps 2.7 and 8.5 fit switches whose wires this task solders.
