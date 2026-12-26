---
id: T-0325
title: Decide whether a change of the station's X and Y offset ends the camera's calibration, and bring ICD-06 section 1a to the service as built
lane: vision
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0295]
needs: none
outputs: [docs/interfaces/ICD-06-vision.md, software/recognition/, software/service/station.py, software/service/test_pickplace.py, docs/interfaces/ICD-05-catalog-schema.md, docs/interfaces/ICD-04-service-api.md, software/app/openapi.yaml, lanes/vision/findings/T-0325.md]
claimed_by: R-20261226-1402-worker-T-0325
---

## Goal

A full wall calibration rewrites the station's own offset (ICD-05 3.11, position 7), which moves the card in the picture.
`recog.CALIBRATION_SETTINGS` has no key for it, so the service keeps using a camera calibration taken at the old place.

## Context

- `lanes/app/findings/T-0295.md` (Impacts, Proposed next tasks); `software/service/station.py` `settings()` and `status()`;
  `software/service/STATE_MACHINE.md` section 13, "Not checked".
- ICD-06 section 1a, "The station calibration record": way (b), the difference picture, finds a card past the grid.
- Whether the firmware uses the stored offset at `GOTO_STATION`: ICD-03 section 6 and T-0314 (sim).

## Acceptance criteria

- [ ] The effect of an offset change on identification is scored on the simulated station, at least at 0.5, 1 and 2 mm, in CI.
- [ ] Either `settings` gains a key (with a tolerance if one is justified) and the service, ICD-04, ICD-05 and `openapi.yaml`
      follow, or the finding shows the difference picture carries it and section 1a says so.
- [ ] Section 1a's last lines say where the service stores the record and how it is taken (ICD-05 3.12, ICD-04 "Calibrate the
      camera"), not "proposed in finding T-0237"; ICD-06 stays ready to freeze, or the index row says why not.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The bench measurement of where a card hangs (B-002).

Created by R-20261222-1814-reviewer (2026-12-22).

## Amendment (R-20261222-2311-reviewer, 2026-12-22)

T-0314 merged: `machine.cfg` and the twin both apply the stored offset at `GOTO_STATION`, held to each other by `test_macros.py`. The
twin records how far off the picture is (`xy_error_mm`) but still reads any card there; T-0335 makes that a limit.
