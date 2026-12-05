---
id: T-0043
title: Define hardware adapters and the Pi parity check
lane: sim
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0008-hardware-adapters-and-pi-parity.md]
claimed_by: R-20261205-1836-worker
---

## Goal

Specify the adapter boundary (camera, motion) that lets the service run unchanged on a laptop, in an agent session and on the Pi, and a CI job that builds and tests the service in an arm64 container.

## Context

- `docs/decisions/ADR-0007-simulation-stack.md`
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] Adapter interfaces written down for app, vision and fw to implement
- [ ] CI job demonstrated on a trivial service
- [ ] States what remains untested until a real Pi (camera driver, USB serial, performance)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Simulating suction, friction or card curl from first principles.
