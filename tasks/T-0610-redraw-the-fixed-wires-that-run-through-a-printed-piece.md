---
id: T-0610
title: Redraw the fixed wires that the page draws through a printed piece, and hold the fixed wires' ways in CI
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0564, T-0604]
needs: none
outputs: [demo/components.json, simulation/blueprint/tubes.py, simulation/blueprint/test_tubes.py, lanes/demo/findings/T-0610.md]
claimed_by: R-20270102-1414-worker-T-0610
---

## Goal

T-0564 found that 12 of the 17 wires and cords that stand still share volume with something on the page, six of them with a printed piece: `w-brick-lead`, `w-24v`, `w-pi-power` and `w-x-home` with the tower base, two strip leads with `bin00`. After this task none is drawn through a printed piece, and CI keeps it so.

## Context

- `lanes/demo/findings/T-0564.md`, "Could the wires be held the same way?"; `crossings()` in `simulation/blueprint/tubes.py`
- `lanes/elec/scripts/cable_runs.py` holds some of these ways already: settle first which of the two holds which run, and say so in both files
- T-0604 moves the starts of `w-pump` and `w-valve`, so it comes first

## Acceptance criteria

- [ ] Each of the six is redrawn through the opening it really uses. If a printed piece has no opening for it, that is a fault of the design: say so and propose the task, do not hide it in a list.
- [ ] Every fixed wire is set against what is drawn, except one that `cable_runs.py` holds, which is named with that script. A wire may share volume with the plug or pin it ends at, each listed with its limit and reason. A planted crossing fails a test.
- [ ] No bend check: no cable's least radius has been read. The output says so.
- [ ] `demo` stays inside its time limits; `demo`, `elec cables` and `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The wires on the retriever and in the chains. The guide's steps (T-0414).

Created by R-20270101-0649-reviewer (2027-01-01) from the review of T-0564 (#858).
