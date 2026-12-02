---
id: T-0041
title: Build the machine twin with fault injection
lane: sim
phase: F1
status: claimed
priority: 1
depends_on: [T-0018]
needs: none
outputs: [simulation/twin/, lanes/sim/findings/T-0041.md]
claimed_by: R-20261202-0224-worker-sim
---

## Goal

A Python model of the 3 x 2 wall: pockets as ordered stacks, picker position, cup state, switches. It consumes motion commands and can inject double picks, missed picks and jams at configurable rates.

## Context

- `docs/decisions/ADR-0007-simulation-stack.md`
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] Unit tests cover pick, place, dig and each fault
- [ ] Fault rates are parameters tagged [assumed] until B-002
- [ ] Interface matches the draft catalog schema's notion of pocket and position
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Simulating suction, friction or card curl from first principles.
