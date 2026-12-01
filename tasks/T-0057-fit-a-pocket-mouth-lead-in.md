---
id: T-0057
title: Fit a pocket-mouth lead-in
lane: cad
phase: F1
status: claimed
priority: 2
depends_on: [T-0012]
needs: none
outputs: [cad/parts/pocket_study.py, lanes/cad/findings/T-0057.md]
claimed_by: R-20261201-2125-worker
---

## Goal

ADR-0003 shows a card can only be placed reliably if each pocket mouth has a lead-in of at least 2.5 mm per side, which uses nearly all the 8.5 mm (X) and 8.1 mm (Y) between neighbouring cards. Model one pocket with its neighbours in build123d and report whether the lead-in, a printable wall and the card clearance fit the current 72 × 97 mm pitch, or what pitch and block size they need.

## Context

- `docs/decisions/ADR-0003-axes.md` (Required positioning accuracy)
- `docs/decisions/ADR-0002-pick-head.md` (pocket-mouth lip)
- `docs/evidence-audit.md` (C-02, C-07, C-42)
- `cad/README.md`
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] A parametric part builds in CI with card size, clearance, lead-in and wall as named constants (card 63.5 × 88.9 mm)
- [ ] Finding states whether the lead-in and the separator lip can coexist at the pocket mouth
- [ ] If the pitch must grow: new pitch, new block size, check against the 250 mm limit, and the change in pockets per block and wall width
- [ ] States that this touches headline decision 3 of the mech record if block size changes
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- The full storage block
