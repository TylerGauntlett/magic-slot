---
id: T-0265
title: Make ICD-05 3.11 say what the service keeps for a floor, write the level record when it is sent, and test the calibration job's stop and fault paths
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0226]
needs: none
outputs: [software/service/, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0265.md]
claimed_by: R-20261211-0936-worker-T-0265
---

## Goal

ICD-05 section 3.11 and the service agree on which floor a calibration keeps and when the level record is written, and the real calibration job's stop and fault paths are held by tests. ICD-05 cannot be marked ready while its text contradicts the code.

## Context

- `lanes/app/findings/T-0226.md` (judgment call "The floor a calibration keeps") and the review of #300 in `sync/runs/R-20261211-0846-synth.md`.
- ICD-05 section 3.11 says an occupied pocket's `floor_z` "stays as it was" and a floor past the bound keeps "the earlier figure, or the drawing's". `Machine.floor_from` (`software/service/pickplace.py`) returns the land less 37.8 mm in both cases and `_keep` overwrites: review measured an occupied third pocket's floor go from −141.7936 to −141.7378 when a column was added `[measured: review of #300]`. The finding's call matches the code; the document and the schema comment on `floor_z` are what is wrong, unless you decide the document is right and change the code. Decide, and make both say one thing.
- `service_level_cal` is written only when a job finishes, though 3.11 says "when a job sends it". After a stopped full run the firmware held `{0: 0.588, 1: 0.779}` and the record `{}`, so a later partial run can lower a level the firmware holds.
- `software/service/calibration.py` `Job.tray` takes a fifth reading and never checks it before raising (`TRAY_READS` = 4 from one reading); its docstring says four.
- The real job's stop and fault paths have no tests (`CalibrationStopped` is reached only through a stub). Review probed them by hand and they behaved: a shutdown ends `FAULT` and `fault_cleared` recounts and rechecks; "No trigger" on the first touch homes, re-measures and finishes; a refusal re-homes to `IDLE` with the column `uncalibrated`; Stop now ends `FAULT stopped`.
- A calibration that keeps stopping is tried again at every count, including each job's first cycle.

## Acceptance criteria

- [ ] ICD-05 3.11, the schema comment on `floor_z` and `Machine.floor_from` state one rule; a test fails if an occupied pocket's kept floor departs from it.
- [ ] The level record is written when the offsets are sent (or 3.11 says when it is, and a partial run after a stopped full run cannot lower a level the firmware holds); a test shows it.
- [ ] `Job.tray` reads as its docstring says; the last reading is checked before it raises.
- [ ] Tests drive the real job through a shutdown, a probe error on the first touch, a refusal and Stop now, and state how many times a stopping calibration is retried before a person is asked.
- [ ] `pytest software` and `pytest simulation/e2e` pass; `software/app/test_icd04_openapi.py` still passes; every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Recalibrating a shifted column; ICD-04's calibration surface (both app, proposed; the second belongs with T-0261). Moving the shared job out of `simulation/twin` (sim, proposed).

Created by R-20261211-0846-synth (2026-12-11).
