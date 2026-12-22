---
id: T-0171
title: Show the starter, a column being pushed on, the rails and rack meeting, and the count changing
lane: demo
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0192]
needs: none
outputs: [demo/, simulation/blueprint/, lanes/demo/RECORD.md, lanes/demo/findings/T-0171.md]
claimed_by: R-20261222-0540-worker-T-0171
---

## Goal

The blueprint must show Tyler's O-5: a 2 × 2 starter, a 1 × 2 column joining it, the rails and rack meeting inside the box, the end cap moving, the cart driving to the cap and the column count changing. ADR-0027 is not done as a headline until the blueprint shows it (CLAUDE.md).

## Context

- `docs/decisions/ADR-0027-*.md` ("Adding a column" steps); `lanes/cad/findings/T-0167.md`; ADR-0017, ADR-0022, ADR-0026
- T-0151 (belt drives) is amended: the track belt is gone; coordinate with what it merged

## Acceptance criteria

- [ ] A step in the walk-through adds the column: parts move, the joint closes, the measure move runs, the page states the count and capacity before and after
- [ ] The page tests in `demo/tests` cover it; the demo check and collision sweep pass; pictures are rendered by CI, none committed
- [ ] `lanes/demo/RECORD.md` updated
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- CAD changes (propose them)

## Amendment (R-20261206-0922-synth, 2026-12-06)

T-0167 merged as a decomposition with the rack curb drawn. The wall as starter plus add-on arrives with **T-0192**; this task now waits on that.
