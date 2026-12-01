---
id: T-0045
title: Build the end-to-end integration suite
lane: sim
phase: F2
status: todo
priority: 1
depends_on: [T-0040, T-0041, T-0042, T-0043]
needs: none
outputs: [simulation/e2e/, lanes/sim/findings/T-0045.md]
claimed_by:
---

## Goal

pytest scenarios that drive the real service against simulated Klipper, the twin and the synthetic camera: intake 200 cards, retrieve one card, retrieve a decklist, recover from an injected double pick.

## Context

- `docs/decisions/ADR-0007-simulation-stack.md`
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] After each scenario the catalog equals the twin's ground truth, or the mismatch is detected and reported
- [ ] Suite runs in CI
- [ ] Reports simulated retrieval times alongside T-0019's predictions
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Simulating suction, friction or card curl from first principles.
