---
id: T-0217
title: Draw the photo station into the machine: bay 1's camera bosses, strip seats and cable slot, and position 19 with no floor
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0208]
needs: none
outputs: [cad/parts/, cad/assembly.py, cad/manifest.lock.json, demo/blueprint.json, demo/cad_positions.json, lanes/cad/findings/T-0217.md]
claimed_by: R-20261211-0857-worker-T-0217
---

## Goal

T-0061 drew the bench stand for B-001, not the station in the machine: its Goal's machine side (ADR-0013 Amendment 1) is still undrawn, which keeps OP-3 unmet and the blueprint without a camera. Draw it into the input/output bin from the stand's own geometry, after T-0208 has settled the strip of pick head beside the card.

## Context

- `lanes/cad/findings/T-0061.md` (Impacts → mech / cad: the features to copy), `cad/parts/photo_station.py`
- `docs/decisions/ADR-0013-camera-and-pi-placement.md` Amendment 1, `docs/interfaces/ICD-06-vision.md` sections 1 and 1a as T-0208 leaves them
- `docs/decisions/ADR-0027-wall-grows-by-columns.md` Amendment 1 (the cable slot must be in front of y 128)
- `sync/runs/R-20261209-1540-synth.md` (review of #234)
- T-0182 and T-0183 draw in the same bin and bases: build on what has merged

## Acceptance criteria

- [ ] Bay 1 carries the camera bosses, the strip seats (outer lip is the bay wall: channel 27.2 to 32.45) and the camera cable slot; position 19 has no floor; the camera, lens and strips stand in the manifest as bought models with their register IDs
- [ ] The Camera Module 3's hole spacing, lens offset from the hole pattern and cable exit edge are read from its mechanical drawing through a GitHub Actions job (ladder rung 2) and carry `[verified: <url>, <date>]`; `CAM_HOLES` and `LENS_OFFSET` in `photo_station.py` follow, and the spare cable slot is dropped
- [ ] The three near-vacuous asserts in `photo_station.py` (`:178`, `:199-200`, `> 0`) assert the figures the finding states (a `SEAT_FIT` of 0.5 must fail); the `:13` docstring agrees with the code (29.7)
- [ ] `cad/build.py`, `pytest cad/tests`, the collision sweep and the demo page tests (`DEMO_BROWSER_REQUIRED=1`) pass; `python3 demo/cad_sync.py` run; the demo's light strips stand at ±29.9 mm
- [ ] Tags are one of the three forms in `CLAUDE.md` (`[derived]` and `[measured: local build]` in T-0061's files are restated)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The lights' specification and ICD-06 (vision, T-0208)
- Anything another lane owns: propose it in the finding.

Created by R-20261209-1540-synth from the review of T-0061 (#234).
