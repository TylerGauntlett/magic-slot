---
id: T-0597
title: Have B-007 read what lens position the camera's calibration found, and how long it took
lane: qa
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0547]
needs: none
outputs: [human/bench/B-007-first-build.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0597.md]
claimed_by:
---

## Goal

Since T-0547 "Calibrate the camera" moves the lens on the open camera and waits 0.5 s for it to arrive `[assumed]`. If the lens is slower, the calibration still finishes, with the focus beside the true one, and nothing
says so. After this task the first build reads the one figure that shows it.

## Context

- `lanes/app/findings/T-0547.md`, "What is not shown" and "Proposed next tasks"; `software/service/pi_camera.py` `LENS_S`; `software/service/focus.py`
- ICD-05 3.12: `service_station_cal.settings` holds `lens_position` and `px_per_mm`; `human/bench/B-001*`, row A4 (the lens's best position)
- `release/guide/SETUP.md` steps 7.5 to 7.8; B-007 has no step about the camera yet

## Acceptance criteria

- [ ] B-007 has one step after the camera's calibration: read the stored `lens_position` with a line given on the page, compare it with B-001 row A4's best (within 0.1 dioptres, or the finding says why another figure), and note the
      minutes the calibration took. The two were read at different heights: the step or its pass line allows for that.
- [ ] "If not" tells a lens that had not arrived (raise `LENS_S`, calibrate again) from a card height that differs.
- [ ] The line that reads the figure is run against a catalog a calibration wrote, in a test or in the finding.
- [ ] The record and `lanes/qa/thresholds.md` have the row, or the finding says why it is "record only". `board` and what starts are green. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing the sweep or its waits. `SETUP.md`'s text (`docs`).

Created by R-20261231-1907-reviewer (2026-12-31) from the review of T-0547 (#842).
