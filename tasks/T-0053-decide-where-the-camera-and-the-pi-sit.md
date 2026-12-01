---
id: T-0053
title: Decide where the camera and the Pi sit
lane: elec
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [docs/decisions/ADR-0013-camera-and-pi-placement.md]
claimed_by: R-20261201-2101-worker
---

## Goal

ADR-0006 needs about 125 mm of clear height under the held card and the camera's flat cable is 150–200 mm, while the carriage travels about 0.6 m from the plinth. Choose between a camera on the carriage with a long or extended cable, the Pi riding on the picker, and a fixed photo station the picker visits, so `mech` can draw the carriage and `elec` the harness.

## Context

- `docs/decisions/ADR-0006-camera.md`, `docs/decisions/ADR-0003-axes.md`, `docs/decisions/ADR-0002-pick-head.md`
- `docs/evidence-audit.md` (C-15: Magic Sorter uses a camera-over-Ethernet extender; C-23)
- `lanes/mech/INBOX.md`, `lanes/vision/INBOX.md`
- `lanes/elec/LANE.md`, `lanes/elec/INBOX.md`

## Acceptance criteria

- [ ] At least three options compared, each with a verified part link for whatever it needs to buy (cable, extender) and its effect on carriage height, moving mass, cable flexing and seconds per card move
- [ ] Recommendation with a fallback, and the envelope numbers `mech` must reserve
- [ ] States the effect on headline decisions in the mech and vision records (this is headline tier: status Proposed)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Designing the carriage or the photo station
