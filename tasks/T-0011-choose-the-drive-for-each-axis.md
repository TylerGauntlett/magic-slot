---
id: T-0011
title: Choose the drive for each axis
lane: mech
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0003-axes.md]
claimed_by: R-20261201-2028-worker
---

## Goal

For track, lift and reach: rack-and-pinion versus belt on bought extrusion versus leadscrew; travel, load, resolution, and what a beginner can assemble.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] Required positioning accuracy per axis derived from pocket and card dimensions, with working shown
- [ ] Recommendation per axis with fallback
- [ ] Works for the 3 × 2 MVP wall (three track segments, two-level column) and states how it extends beyond it
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
