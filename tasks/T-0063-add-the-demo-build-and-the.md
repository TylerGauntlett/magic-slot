---
id: T-0063
title: Add the demo build and the photo station to the twin
lane: sim
phase: F1
status: todo
priority: 2
depends_on: []
needs: none
outputs: [simulation/twin/, demo/, lanes/sim/findings/T-0063.md]
claimed_by:
---

## Goal

The 3D demo (`demo/`, ADR-0014) is the review artifact. Give the twin the photo station of ADR-0013 (29 storage pockets, a photo position, a photograph step at intake), take the demo's wall dimensions from the twin's parameters only, and add the cad lane's real part outlines to the demo where they exist.

## Context

- `docs/decisions/ADR-0014-autonomous-lanes.md`, `demo/README.md`, `docs/decisions/ADR-0013-camera-and-pi-placement.md`
- `lanes/sim/findings/T-0041.md`, `lanes/cad/findings/T-0057.md`
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] Twin tests still pass; new tests cover the photo step and the two station pockets
- [ ] `python3 demo/build.py` shows the station and intake stopping over it; the `demo` CI job is green
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0545-synth from the findings merged on 2026-12-04.

## Since ADR-0015 (2026-12-04)

The demo now shows the enclosed bins using `params.ENCLOSED_ROLES` and `params.STATION_POCKETS` while the twin's
defaults are unchanged. This task also: makes that layout the twin's default (29 storage pockets, station positions
not usable for storage), adds the retract-into-corridor move for level changes with its time cost, and removes the
demo's special handling of the photo pose.
Also (front trays, ADR-0015 addendum 2): the demo's "close", "hook" and "eject" frames are drawn, not simulated. Add
an eject-tray command to the twin with its time cost, and a fault for an unseated tray.
