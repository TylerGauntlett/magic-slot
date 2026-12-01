---
id: T-0055
title: Choose the reach-arm guide
lane: mech
phase: F1
status: todo
priority: 2
depends_on: [T-0053]
needs: none
outputs: [lanes/mech/findings/T-0055.md]
claimed_by:
---

## Goal

ADR-0003 chose a belt for the reach axis but left its guide open: a 200 mm cantilever must stay level inside the pocket headroom. Choose between a miniature linear rail and a V-slot arm on wheels, and bound the droop at full reach.

## Context

- `docs/decisions/ADR-0003-axes.md` (Reach Y)
- `docs/decisions/ADR-0013-camera-and-pi-placement.md` (what the arm carries)
- `lanes/mech/LANE.md`, `lanes/mech/INBOX.md`

## Acceptance criteria

- [ ] Two or more guides compared with verified part links and prices
- [ ] Droop at 200 mm estimated with the working shown, against the headroom available
- [ ] Recommendation with fallback
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Arm CAD
