---
id: T-0046
title: Draft the sim lane architecture record
lane: sim
phase: F1
status: todo
priority: 2
depends_on: [T-0040, T-0041, T-0042, T-0043]
needs: none
outputs: [lanes/sim/RECORD.md]
claimed_by:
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
