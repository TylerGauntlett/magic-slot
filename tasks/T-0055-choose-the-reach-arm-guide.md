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

## Re-scoped 2026-12-04 by ADR-0016 (R-20261204-0814-synth)

The reach axis is no longer a sliding arm. It is a **fixed beam** from the lift carriage to the front row, with the
head running along it. Read `docs/decisions/ADR-0016-bin-module-mechanics.md` first. The criteria above now mean:

- [ ] Two or more guides and a belt or cord drive compared **for a head on a fixed beam inside a 15 mm band** (164 mm cantilever, 117 mm travel), with verified part links and prices
- [ ] Droop estimated at the front row (not "at 200 mm"), against `LID_CLEARANCE_MM` in `simulation/twin/params.py`
- [ ] Finding includes Judgment calls

## Amended by R-20261204-1828-synth (2026-12-04)

From T-0068 (`lanes/cad/findings/T-0068.md`): the reach shaft and pulley collide with the top guide rail on the top level, and the beam root needs deciding. Settle both here and amend ADR-0016.
