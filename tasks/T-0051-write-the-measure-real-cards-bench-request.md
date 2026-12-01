---
id: T-0051
title: Write the measure-real-cards bench request
lane: mech
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [human/bench/B-004-measure-cards.md]
claimed_by: R-20261201-2101-worker
---

## Goal

A bench request Tyler can do in ten minutes with calipers and no purchase: true card width, height, thickness and the loose height of a 100-card stack, for plain and foil cards. Two sources disagree by 0.5 × 0.9 mm, which is most of the pocket clearance; this closes audit item O-01 before any pocket is drawn.

## Context

- `docs/evidence-audit.md` (C-02, C-04, C-07, O-01)
- `docs/decisions/ADR-0003-axes.md` (lead-in budget)
- `meta/templates/bench.md`; B-003 is reserved for the tolerance coupon (T-0013)
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] Request lists the tools needed and says what to do if Tyler has no calipers
- [ ] Says how many cards of which kinds to measure (old, new, foil, curled) and how to measure loose stack height repeatably
- [ ] Record table has a row per measurement and states which design number each one replaces
- [ ] States the decision rule: which pocket size follows from which result
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Pocket design itself
