---
id: T-0020
title: Set pass thresholds for bench tests and gates
lane: qa
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [lanes/qa/thresholds.md]
claimed_by: R-20261204-0805-worker-qa
---

## Goal

Propose numeric pass/fail thresholds for pick failures, double picks, recognition accuracy and cycle time, with the reasoning.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/qa/LANE.md`, `lanes/qa/INBOX.md`

## Acceptance criteria

- [ ] Each threshold tied to its effect on catalog integrity or user time
- [ ] Marked as proposals for approval at G1
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
