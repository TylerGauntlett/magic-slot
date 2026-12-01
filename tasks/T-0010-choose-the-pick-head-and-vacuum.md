---
id: T-0010
title: Choose the pick head and vacuum concept; design the pick-rig bench test
lane: mech
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0002-pick-head.md, human/bench/B-002-pick-rig.md]
claimed_by: R-20261201-2022-worker
---

## Goal

Select cup size and type, pump, valve and double-pick separation method from documented examples, and write bench test B-002 (500 pick-and-place cycles on one pocket).

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] ADR compares at least two cup/pump options with verified part links
- [ ] B-002 lists every printed and bought item and the measurements to record
- [ ] States what result would send us to a roller feeder instead
- [ ] Tubing and cable run sized for the 3 × 2 wall's full travel
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
