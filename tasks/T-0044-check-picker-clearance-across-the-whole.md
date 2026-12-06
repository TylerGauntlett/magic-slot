---
id: T-0044
title: Check picker clearance across the whole wall
lane: sim
phase: F3
status: dropped
priority: 1
depends_on: [T-0011, T-0012]
needs: none
outputs: [simulation/assembly/, lanes/sim/findings/T-0044.md]
claimed_by:
---

## Goal

Assemble the CAD for the 3 x 2 wall and sweep the picker through every pocket, input and output position; fail on any interference or out-of-reach pocket.

## Context

- `docs/decisions/ADR-0007-simulation-stack.md`
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] Runs in CI on every CAD change
- [ ] Report lists minimum clearance per pocket
- [ ] Uses measured tolerances from B-003 once available, [assumed] before
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Simulating suction, friction or card curl from first principles.

## Amended by R-20261204-1903-synth (2026-12-04)

Dropped on the sim report's proposal (T-0046): lane `cad`'s retriever-envelope check (T-0068, 584 pairs at every pocket and the well) is the static clearance check, and lane `demo`'s T-0081 checks every replayed move. A second sweep in `sim` would duplicate both. Reopen only if T-0081 is dropped.
