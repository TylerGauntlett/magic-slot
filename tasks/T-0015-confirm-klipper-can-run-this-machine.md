---
id: T-0015
title: Confirm Klipper can run this machine
lane: fw
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [lanes/fw/findings/T-0015.md]
claimed_by: R-20261201-2030-worker
---

## Goal

From Klipper and Moonraker documentation, establish how to configure three non-printer axes, switched outputs for pump and valve, a contact probe for stack height, and how the service sends commands and receives errors.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/fw/LANE.md`, `lanes/fw/INBOX.md`

## Acceptance criteria

- [ ] Each capability cited to current official documentation
- [ ] A skeleton config sketch for the proposed axes
- [ ] Any gap that would force a different firmware is stated plainly
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
