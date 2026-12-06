---
id: T-0061
title: Draw the photo station and the B-001 card stand
lane: cad
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [cad/parts/photo_station.py, cad/manifest.lock.json, lanes/cad/findings/T-0061.md]
claimed_by: R-20261206-0951-worker
---

## Goal

ADR-0013 puts the camera in a fixed photo station in the plinth, in front of the input pocket. Draw the station block (two front positions open), camera, light and shroud mount, and B-001's card stand as the same geometry so the bench test matches the machine.

## Context

- `docs/decisions/ADR-0013-camera-and-pi-placement.md`, `docs/decisions/ADR-0006-camera.md`, `lanes/elec/findings/T-0053.md`
- `lanes/cad/findings/T-0057.md` (pocket numbers, 49.2 mm headroom), `human/bench/B-001-recognition-bench.md`
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] Builds in CI, every printed piece ≤ 250 mm, in the lock file
- [ ] Lens-to-card 110 mm, 125 mm clear height and 130 mm light width from ADR-0006 asserted in the part file
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0545-synth from the findings merged on 2026-12-04.
