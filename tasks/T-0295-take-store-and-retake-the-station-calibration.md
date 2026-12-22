---
id: T-0295
title: Take, store and retake vision's station calibration in the service, and refuse to file at the station without one
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [software/service/, software/app/openapi.yaml, docs/interfaces/ICD-04-service-api.md, docs/interfaces/ICD-05-catalog-schema.md, software/service/STATE_MACHINE.md, lanes/app/findings/T-0295.md]
claimed_by: R-20261222-1700-worker-T-0295
---

## Goal

The service owns a station calibration: it takes one, stores it, checks it before use, retakes it when the camera settings change, and never files a card at the station without one.

## Context

- `lanes/vision/findings/T-0237.md` and `lanes/app/INBOX.md` (from T-0237, from T-0208): `recog.StationCalibration`, `calibrate`, `identify(..., station=)`; one empty picture and **five or more** with a card (`recog.CALIBRATION_CARDS`, T-0282; `calibrate` accepts fewer, so the service must hold the count, and raises `ValueError` with a sentence fit to show when a card is missing or far from the others: ask for the pictures again); without one `identify` falls back to `locate` and almost nothing at the station is confident (0 of 40 in CI).
- ICD-06 sections 1 and 1a; ICD-05 has no row for the calibration; ICD-04 has no request for it (T-0261 edits ICD-04, T-0268 ICD-05: merge `main` first).
- ICD-04 is stated twice: the document and `software/app/openapi.yaml`.

## Acceptance criteria

- [ ] The service takes the calibration through the simulated camera, stores it with its `settings`, compares them before use and asks for a retake when they differ; it passes it to `recog.Vision(..., station=)`.
- [ ] Filing at the station without a valid calibration is refused with a named reason; a `CaptureError` saying "retake the calibration" is a `sensor_failed` fault; both are in `STATE_MACHINE.md` with tests.
- [ ] ICD-05 gains the row and ICD-04 the request ("Calibrate the camera"), with `openapi.yaml` and `test_icd04_openapi.py` in step.
- [ ] `pytest software` passes; the finding tells docs what the setup step must say.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Timing recognition on the Pi (T-0239); the setup guide's step (docs, proposed).

Created by R-20261213-1623-synth (2026-12-13).
