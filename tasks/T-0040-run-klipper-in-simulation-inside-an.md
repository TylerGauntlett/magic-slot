---
id: T-0040
title: Run Klipper in simulation inside an agent session
lane: sim
phase: F1
status: review
priority: 1
depends_on: []
needs: none
outputs: [simulation/klipper/, lanes/sim/findings/T-0040.md]
claimed_by: R-20261201-2040-worker
---

## Goal

Get Klipper running without hardware and without Docker (batch mode and/or a simulated MCU built natively), load a three-axis config, and document one command that does it. Add a CI job using the container route with Moonraker.

## Context

- `docs/decisions/ADR-0007-simulation-stack.md`
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] A script reproduces the setup from a clean session — **partly met**: proven from a clean CI runner, not inside an agent session (see finding)
- [x] A sample config with three axes, two switched outputs and a probe loads without error
- [x] States clearly what the simulated MCU does not model (missed steps, real endstops)
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts and Proposed next tasks

## Out of scope

- Simulating suction, friction or card curl from first principles.

## Notes from the run

- The goal's "CI job using the container route with Moonraker" was not achieved; proposed as a next task in the finding.
