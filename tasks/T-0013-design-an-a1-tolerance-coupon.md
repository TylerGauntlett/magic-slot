---
id: T-0013
title: Design an A1 tolerance coupon
lane: cad
phase: F1
status: claimed
priority: 2
depends_on: [T-0012]
needs: none
outputs: [cad/coupons/, human/bench/B-003-tolerance-coupon.md]
claimed_by: R-20261201-2115-worker
---

## Goal

A small test print that measures the clearances this printer actually holds (card pocket fit, pin-and-hole joints, rack tooth mesh) so later parts use measured numbers.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] Coupon prints in under two hours [assumed until sliced]
- [ ] Bench request tells Tyler exactly what to measure and record
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
