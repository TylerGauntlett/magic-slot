---
id: T-0002
title: Create the risk register
lane: sys
phase: F0
status: review
priority: 2
depends_on: []
needs: none
outputs: [docs/risks.md]
claimed_by: R-20261201-2111-worker
---

## Goal

Turn the risk table in the architecture into a register each lane can own: risk, owner lane, how it will be proven or retired, and which bench test or task does that.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/sys/LANE.md`, `lanes/sys/INBOX.md`

## Acceptance criteria

- [x] Every risk has one owner lane and one retiring test or task
- [x] Risks with no retiring activity are flagged
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
