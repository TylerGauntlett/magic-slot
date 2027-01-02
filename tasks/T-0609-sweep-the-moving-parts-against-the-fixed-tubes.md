---
id: T-0609
title: Put the fixed air tubes into the collision sweep as things that stand, so a moving part that meets one is red
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0564]
needs: none
outputs: [simulation/blueprint/collide.py, simulation/blueprint/test_tubes.py, lanes/demo/findings/T-0609.md]
claimed_by: R-20270102-1346-worker-T-0609
---

## Goal

T-0564 sets the five tubes that stand still against everything drawn, with the retriever at its reference pose only. After this task the retriever's moves are swept against those tubes too, so a pass says that the machine clears them wherever it goes.

## Context

- `lanes/demo/findings/T-0564.md`, "What it does not say" and Proposed next tasks; `simulation/blueprint/tubes.py` `fixed()` and `solid()`; `obstacles()` in `simulation/blueprint/collide.py`
- ICD-02 section 7 says that tubes are in no sweep, and so do `as_bought.py`'s docstring and OP-6's line (T-0567): bring each sentence in line

## Acceptance criteria

- [ ] Every tube of `fixed()` is an obstacle in the sweep at its own diameter; a planted tube in the way of a move turns it red in a test.
- [ ] What the sweep finds on `main` is redrawn, or listed with its owner and reason; the finding gives the closest pass.
- [ ] The places that say tubes are in no sweep now say which are. The tubes on the retriever stay named as not swept.
- [ ] `collide` stays inside its time limit (the finding says what it costs); `demo` and `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Wires and cords (T-0610). The tubes on the retriever and in the chains.

Created by R-20270101-0649-reviewer (2027-01-01) from the review of T-0564 (#858).
