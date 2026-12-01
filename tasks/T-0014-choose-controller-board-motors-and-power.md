---
id: T-0014
title: Choose controller board, motors and power supply
lane: elec
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0005-controller-and-power.md]
claimed_by: R-20261201-2023-worker
---

## Goal

Select a currently available 3D-printer control board with enough stepper drivers and switched outputs for three axes, pump and valve; motors; power supply; Pi power.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/elec/LANE.md`, `lanes/elec/INBOX.md`

## Acceptance criteria

- [ ] Verified availability and price for each part
- [ ] Power budget table with margins
- [ ] Spare outputs noted for later expansion
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
