---
id: T-0399
title: Write chapter 3 of the assembly guide: mount the control board, the Pi, the regulator, the pump and the valve in the bases
lane: docs
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0378]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0399.md]
claimed_by: R-20261224-0734-worker-T-0399
---

## Goal

A reader puts the electronics into the open bases. Chapter 3 is one `OPEN`, yet chapters 4 and 5 already wire a board that no step has mounted.

## Context

- `release/guide/ASSEMBLY.md` chapters 3, 4 and 5 and their `OPEN`s; `lanes/docs/findings/T-0378.md`, "Proposed next tasks"; `release/guide/STYLE.md`
- ICD-02 section 7 (the table of places and fixings) and section 8 (`W06` to `W08`, `W16`, `W20`); `lanes/cad/findings/T-0311.md`, "Impacts" (the two decks)
- T-0301 has a deck step for chapter 3 and the first-power check: take the deck step over here, and say so in the finding; the power check stays there

## Acceptance criteria

- [ ] Steps mount the board on its tray, the Pi, the regulator, the pump, the valve and the tee, each with its drawn fixing, its way round, a Check and an If not.
- [ ] The order works by hand: what a deck covers goes in before the deck, and the track loop's lane stays free. Where a driver's reach is not known, it says so.
- [ ] `W06`, `W07` and `W08` are joined as steps, or stay an `OPEN` that names what is missing (the fan leads' plus: T-0400).
- [ ] Chapters 4 and 5 agree with it: what they say is already mounted is, and their `OPEN` on the valve, pump and regulator goes or shrinks.
- [ ] No chapter passes STYLE.md's 12 steps. `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The first-power check (T-0301); the cable chains and the wires in them.

Created by R-20261224-0412-reviewer (2026-12-24) from review of T-0378 (#493).

## Amendment (R-20261224-0525-reviewer, 2026-12-24)

T-0385 (#497) renumbered the assembly guide once more: chapter 1 (sensor wires and joint contacts, at the bench) is new, chapter 0 stays, and T-0378's chapters 1 to 20
are 2 to 21 (a step keeps its own number, 17.5 is 18.5); table in `lanes/docs/findings/T-0385.md`. **"Chapter 3" in this task is chapter 4**, and
chapters 4 and 5 are 5 and 6. The board base now also holds the loose wires W15 left and W15 right (chapter 1's table, step 2.9): say where they lie while the board goes in.
