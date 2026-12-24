---
id: T-0426
title: Refuse card jobs on a real wall that was never calibrated
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0407]
needs: none
outputs: [software/service/jobs.py, lanes/app/findings/T-0426.md]
claimed_by: R-20261224-2053-worker-T-0426
---

## Goal

A new machine moves no card until its wall has been calibrated once. Today every counted column is `ready` at the first count with no calibration on record, so
the app would file cards by the drawing's positions if the owner skipped step 7.2 of the setup guide.

## Context

- `lanes/app/findings/T-0407.md`, "Proposed next tasks" and the second judgment call (a new machine's columns are `present` and `ready`)
- `software/service/jobs.py` (`refusal`: `wall_uncalibrated` is given only for a calibration that was lost, `Machine.calibration_lost`); `software/service/wall.py` (`reconcile`)
- ICD-04 section 1 (the order of refusals), ICD-05 sections 3.10 and 3.11, `software/service/STATE_MACHINE.md` section 11; `release/guide/SETUP.md` step 7.2

## Acceptance criteria

- [ ] On a machine with no finished wall calibration on record, a job that moves cards is refused as `wall_uncalibrated`, at two, three and four columns, and the app says what to do;
      the calibration itself, and jobs that move no card, are not refused.
- [ ] A calibration that finished lifts the refusal and a restart keeps it lifted; one that stopped half way does not lift it.
- [ ] Tests in CI show both through `MoonrakerMotion` (`test_moonraker.py`, class `Real`). The twin's demo and `sim e2e` still start without a person's step, and the finding says how
      they get their record.
- [ ] The documents that describe the refusal (ICD-04, ICD-05, `STATE_MACHINE.md`) agree with the code; a change to an ICD is text for a state that has a name already, or the finding says why not.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The Pi's inputs (T-0395); how the calibration measures; whether the station's offset ends its calibration (T-0325).

Created by R-20261224-1500-reviewer (2026-12-24) from review of T-0407 (#524).
