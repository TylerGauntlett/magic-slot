---
id: T-0400
title: Answer the wiring questions the assembly guide leaves open: the switches' bare lugs, the fan leads' plus, the board's power marks and the tray joins
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0378]
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, lanes/elec/findings/T-0400.md]
claimed_by: R-20261224-0856-worker-T-0400
---

## Goal

The guide's chapters 0, 4 and 5 wire the machine but stop at a few questions only `elec` can answer. One may need a part, so they are settled before the order.

## Context

- `lanes/docs/findings/T-0378.md`, "Impacts" (elec); the `OPEN`s of `release/guide/ASSEMBLY.md` chapters 0, 4 and 5 (`grep -n 'OPEN.*'` there)
- ADR-0019 decisions 6, 8 and 11; ICD-02 sections 2, 3, 7 and 8; the switches' pockets in `cad/parts/` (`XHOME_SWITCH_X`, the wall-end, lift, reach, cup and tray switches)

## Acceptance criteria

- [ ] The switches' lugs: bare, sleeved or taped, decided for each of the eight places from the room drawn there. Two board-switch lugs that touch read "never pressed", the
      unsafe way, so "bare" needs a stated reason. Any part it needs is proposed to `bom` with a verified price.
- [ ] Which contact of the FAN0 and FAN1 headers is plus, and how `POWER IN` is marked, from the board maker's drawing or pinout by lookup. If neither shows it, the finding
      gives the reader a meter check that does.
- [ ] How the three tray pairs are joined at the Pi once bins stand on the bases: an order of work, longer leads or a place for the join, with the length each needs.
- [ ] ICD-02 section 8 says that the five-pin lead's fourth wire carries 5 V, is unused, and is cut and taped off (guide step 5.6).
- [ ] Finding written with evidence tags, Impacts (docs: the text for each `OPEN`), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Editing the guide (`docs`); the cover loop's plugs (T-0362, T-0385); where the loose lever connectors lie (`cad`).

Created by R-20261224-0412-reviewer (2026-12-24) from review of T-0378 (#493).

## Amendment (R-20261224-0525-reviewer, 2026-12-24)

T-0385 (#497) renumbered the assembly guide once more: chapter 1 (sensor wires and joint contacts, at the bench) is new, chapter 0 stays, and T-0378's chapters 1 to 20
are 2 to 21 (a step keeps its own number, 17.5 is 18.5); table in `lanes/docs/findings/T-0385.md`. Chapters 4 and 5 named here are 5 and 6.

From T-0385's finding ("Impacts", elec), one criterion more:

- [ ] BL and BR (550 and 300 mm) are cut to the way that the plug's 325 mm lead leaves them, or kept with a stated reason, in `cable_runs.py` and ICD-02 section 6, before T-0309 sizes the
      channels: as drawn about 330 and 280 mm lie spare in each base, near the cart's way. The eight 25 mm bridge wires on the contact halves are counted.
