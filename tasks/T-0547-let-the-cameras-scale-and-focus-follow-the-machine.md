---
id: T-0547
title: Let the camera's scale and focus follow the machine at calibration, and keep both over a restart
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0508]
needs: none
outputs: [software/service/, docs/interfaces/ICD-06-vision.md, lanes/app/findings/T-0547.md]
claimed_by: R-20261231-1632-worker-T-0547
---

## Goal

The camera uses two typed figures: `lens_position` 8.7 and `px_per_mm` 30.1. Neither follows level 1's offset, and no camera setting survives a restart. An offset of −2.0 mm makes the outline wrong by about 1.8 %,
which is the size of error that T-0508 found to cost certain printings, and a lens left at 8.7 then blurs the face past the 2 px allowed. ICD-06 section 1 says how the focus is found; nothing does it yet.

## Context

- `lanes/vision/findings/T-0508.md` ("How the machine gets there", "Proposed next tasks") and `python3 lanes/vision/bowed_focus.py`
- ICD-06 section 1, rows "Focus" and "Field at the card" (**frozen**: a value or a sentence goes in with one change-log line; a new name or field needs an ADR)
- `software/service/pi_camera.py` (`DEFAULTS`, `set`), `software/service/station.py` (`CAMERA_KEYS`, the calibration)

## Acceptance criteria

- [ ] The scale the station calibration is told follows level 1's offset: 30.73 × 112.8 / (115.3 + offset) `[derived from assumed]`; a test shows it at −2.0, 0 and +0.9 mm.
- [ ] "Calibrate the camera" looks for the sharpest lens position over the whole face of its five held cards, averaged, and takes the empty picture at the same lens position; a test on drawn cards (`synth.StationBow`) shows it stops
      where `bowed_focus.py` says a sweep does. If the sweep is too much for one session, the scale and the restart are done and the sweep becomes a child task.
- [ ] Both settings are kept over a restart; a machine never calibrated uses today's defaults.
- [ ] The finding says how much longer the camera's calibration takes, and every page that quotes its time agrees.
- [ ] ICD-06 says what is built. `service` and `sim e2e` are green. Finding with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The lens's real figures (B-001 rows A2 to A4). Autofocus per picture (ICD-06 rules it out).

Created by R-20261229-2153-reviewer (2026-12-29) from review of T-0508 (#759).
