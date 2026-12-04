---
id: T-0046
title: Draft the sim lane architecture record
lane: sim
phase: F1
status: claimed
priority: 1
depends_on: [T-0040, T-0041]
needs: none
outputs: [lanes/sim/RECORD.md]
claimed_by: R-20261204-1844-worker
---

## Goal

Fill in `lanes/sim/RECORD.md` so Tyler can approve what is simulated, what simulation is trusted for, and the integration suite that gates hardware.

## Context

- `docs/decisions/ADR-0007-simulation-stack.md`
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] Every headline decision in plain language with a table of simulated vs bench-only
- [ ] Both boundary lists filled in
- [ ] Status set to Proposed and an approval request added to `human/INBOX.md`
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Simulating suction, friction or card curl from first principles.

## Since ADR-0014

The record is now the lane report: fill every section of `meta/templates/report.md` (summary, headline decisions, what is proven and how, judgment calls, what waits on the physical world). Make each headline decision on best judgement; Tyler reviews afterwards and nothing waits on his tick. Mark the report `Status: Proposed` when done.

## Added by R-20261204-1503-synth

The dependency on T-0042 (synthetic camera) and T-0043 (hardware adapters) was removed so the report can reach Proposed before G1: write the headline decisions that are made (the twin, Klipper in CI, the demo as blueprint under ADR-0017, what simulation is and is not evidence for) and list the camera and adapters as open work, as the mech and elec reports did with theirs. Refresh the report when they land.

## Added by R-20261204-1757-synth

- Write it against the twin as T-0063 left it: enclosed layout exists but is not the default (T-0091, T-0092); ICD-01 and ICD-03 are read from their text by tests; the demo fails on a drawn-only frame.

## Amended by R-20261204-1828-synth (2026-12-04)

The first sentence of `lanes/sim/RECORD.md` is shown on the blueprint panel as the lane's deliverable (T-0084). `demo/` and `simulation/blueprint/` now belong to lane `demo` (ADR-0022): the sim report covers the twin, the simulated controller and camera, and the end-to-end tests.
