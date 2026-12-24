---
id: T-0436
title: Write the steps that fit and set the reach's home switch
lane: docs
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0417]
needs: none
outputs: [release/guide/ASSEMBLY.md, lanes/docs/findings/T-0436.md]
claimed_by:
---

## Goal

A builder fits the reach's home switch on the root block and sets it on the bench, before the reach goes into the machine. The guide builds the reach in chapter 12 and says nothing of this switch.

## Context

- `lanes/mech/findings/T-0417.md` (Impacts: docs); ADR-0016 Amendment 4 D6, "How it is set": the switch screws' own 1.5 mm hex key is the gauge
- `release/guide/ASSEMBLY.md` chapter 0 (lugs, tape, wire lengths), chapter 12 and the tool table
- T-0419 writes the lift's home switch, which stands right behind this one on the same block. Whichever task comes second checks that the first one's screws can still be reached

## Acceptance criteria

- [ ] The switch is fitted with 2 × F-008 from the front and 2 × F-009 in the grooves behind, its wires soldered and taped first, after the beam's edge is level with the column; each step has its Check and If not.
- [ ] It is set with the 1.5 mm key as D6 says, with the two checks (pressed on the stop, let go 5 mm forward). The guide says to try the setting again if the beam is squared again later.
- [ ] The tool table's hex key row and the parts lists name the steps; the counts of F-008 and F-009 agree with `release/bom/bom.csv`.
- [ ] `check_guides.py`, `release checks` and `guide pages` pass; numbers carry evidence tags.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The lift's home switch (T-0419). Any change to a part.

Created by R-20261224-2209-reviewer (2026-12-24) from review of T-0417 (#535). The ids T-0430 to T-0435 are used by #544.
