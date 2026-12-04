---
id: T-0063
title: Add the demo build and the photo station to the twin
lane: sim
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [simulation/twin/, demo/, lanes/sim/findings/T-0063.md]
claimed_by: R-20261204-1537-worker-sim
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

## Added 2026-12-04 from T-0059, T-0064 and T-0065 (R-20261204-0814-synth)

The demo already shows the tower, fixed beam and tray pop (T-0064 redrew it). The twin itself has not followed.
If all of this is more than one session, do the first group and propose child tasks for the rest.

- [ ] Twin travel and timing follow ADR-0016: level change is a trip to the well (`WELL_X_MM`), `TRAVEL_X/Y` take the enclosed values, `POCKET_MOUTH_MM` agrees with finding T-0057
- [ ] A tray-release command (pop to `TRAY_POP_MM`) and a seated switch per tray; tray pockets have a floor 1.8 mm higher (finding T-0065)
- [ ] `power_loss()` and a card that can stay on the cup at a blocked mouth, so the eight unexercised transitions of `software/service/STATE_MACHINE.md` can be tested
- [ ] The demo's shell matches the drawn parts (197 mm bin body, back panels, tray face and runner tails; sizes from `cad/manifest.lock.json`)

Raised to priority 1 by ADR-0017 (decision 2.4): no step in the blueprint may be drawn without being a twin command.

## Added by R-20261204-1503-synth

From T-0023 (`docs/interfaces/README.md` conflicts 1 and 3): rename `FRONT_POCKET_Y_MM` (it now names the rear row); replace `TRAVEL_X_MM`, `TRAVEL_Y_MM`, `TRAVEL_Z_MM` and `POCKET_MOUTH_MM` with the ADR-0016 values; add a test that the twin's geometry equals ICD-01 section 2 and that its command and error names equal ICD-03's. From T-0075: the catalog now has the view `missing`; use it in the consistency check.
