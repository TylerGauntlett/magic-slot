---
id: T-0629
title: Set the fixed wires against each other and against the moving retriever, and part the tray pairs at the top of the tower's corner
lane: demo
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0609, T-0610]
needs: none
outputs: [demo/components.json, simulation/blueprint/tubes.py, simulation/blueprint/collide.py, simulation/blueprint/test_tubes.py, lanes/demo/findings/T-0629.md]
claimed_by:
---

## Goal

Since T-0610 no fixed wire runs through a part that stands still, but two things are not looked at: the wires are not set against each other (the three tray pairs cross at the top of the tower's corner), and the sweep of the moves holds the five air tubes (T-0609) but no wire, though `w-x-home` and the tray pairs lie where the cart and the lift travel. After this task CI answers both.

## Context

- `lanes/demo/findings/T-0610.md`, "What a pass does not say" and Proposed next tasks
- `lanes/demo/findings/T-0609.md`: how a fixed tube became an obstacle; `tube_obstacles()` in `simulation/blueprint/collide.py`; `wires()` in `simulation/blueprint/tubes.py`

## Acceptance criteria

- [ ] The fixed wires stand in the sweep as the tubes do, with a count of their own; a planted wire in the cart's way turns `collide` red. What a move meets is redrawn through a way that is free; if none is free, that is a fault of the design: say so and propose the task.
- [ ] The fixed wires are set against each other and against the fixed tubes; the three tray pairs are parted. Two runs that do touch on purpose are listed with their limit and reason.
- [ ] `demo` stays inside its time limits; `demo`, `elec cables` and `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The wires on the retriever and in the chains. Bends: no cable's least radius has been read.

Created by R-20270102-1802-reviewer (2027-01-02) from the review of T-0610 (#922). Edits no guide and no printed piece, so the order point does not wait for it unless it finds a move that meets a wire with no free way.
