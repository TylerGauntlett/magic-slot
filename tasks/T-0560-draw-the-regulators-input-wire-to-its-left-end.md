---
id: T-0560
title: Draw the lights regulator's input wires to its left end and its output wires from its right
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0552]
needs: none
outputs: [demo/components.json, lanes/demo/findings/T-0560.md]
claimed_by: R-20270101-0204-worker-T-0560
---

## Goal

The page draws one run, `w-lights`, that brings both `W08` (24 V in) and `W09` (5 V out) to the regulator's right end. Since T-0552 the regulator goes in one way only, input at the left, output at the
right (ICD-02 section 7, guide step 4.9). After this task the page shows the wires where a builder will find the terminals.

## Context

- `w-lights` and `regulator` in `demo/components.json`; `lanes/cad/findings/T-0552.md`, Proposed next tasks
- ICD-02 section 7 (the regulator's row, the floor wire lane) and section 8 (`W08`, `W09`); `lanes/elec/scripts/cable_runs.py` has both runs' lengths
- `base_layout.py` keeps "regulator's input wires" and "regulator's output wires", 10 mm past each end at y 34.2 to 54.5

## Acceptance criteria

- [ ] `W08` ends at the regulator's left end and `W09` starts at its right, as one run with two parts or as two; no run passes through the regulator, a stop, the deck's posts or the comb.
- [ ] What the page says about each run (label, note, wire ids) agrees with ICD-02 section 8.
- [ ] No new conflict and no accepted exception; `demo` and `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

The guide's steps for `W08` (T-0414). The pump's wires (T-0556).

Created by R-20261230-0812-reviewer (2026-12-30) from the review of T-0552 (#780).
