---
id: T-0042
title: Build the synthetic camera
lane: sim
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [simulation/camera/, lanes/sim/findings/T-0042.md]
claimed_by: R-20261205-1748-worker
---

## Goal

Generate camera-like images of cards from Scryfall images with perspective, blur, glare and exposure variation, behind the same adapter the real camera will use.

## Context

- `docs/decisions/ADR-0007-simulation-stack.md`
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] Deterministic from a seed
- [ ] Degradation levels are parameters, to be fitted to B-001 photos later
- [ ] Used by T-0017's accuracy measurement or a note on how to plug it in
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Simulating suction, friction or card curl from first principles.
