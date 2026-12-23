---
id: T-0323
title: Send the calibration again from the service's record when the firmware has lost it, and let a full run send every level
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [software/service/calibration.py, software/service/pickplace.py, docs/interfaces/ICD-03-motion.md, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0323.md]
claimed_by: R-20261223-0038-worker-T-0323
---

## Goal

A lost firmware variables file never sends the machine to the drawn centres unnoticed: the service finds it and puts its own record back.

## Context

- `lanes/fw/findings/T-0293.md` (Evidence; Impacts; Proposed next tasks) and its lost-file script. Today nothing is sent again, and even
  a full calibration left 37 of 200 levels unsent, because `Job.levels` sends only a *dz* that differs from the record's.
- ICD-03 section 6 (b) "Restore" and "One bin again" state today's behaviour; ICD-05 section 3.11 keeps the values.
- `software/service/calibration.py` (its docstring quotes "keeps the stored *r*" as ICD-03's words, which it is not), `Machine` in `pickplace.py`.
- ICD-03 is also edited by T-0313; ICD-05 and `pickplace.py` by T-0298 and T-0306: merge `main` first.

## Acceptance criteria

- [ ] Before the first job after a start or a controller restart, the service compares what the firmware holds with its record and sends every
      missing or different offset and level again; if the two cannot be compared through the motion port, the finding says so and the service
      re-sends all of them, or names the fw task that is missing.
- [ ] A **full** calibration sends every level, changed or not. A partial run still never lowers one.
- [ ] A part run places its pockets with the wall's *r* and does not overwrite it, unless the bin's own differs by more than a stated limit
      (the finding proposes about 0.25 mm); or the finding says why this is left as it is.
- [ ] Tests: the variables file lost with the record kept, then a pick at the right place; the record lost with the file kept; a full run
      after a loss leaves no level at 0 that should not be.
- [ ] ICD-03 section 6 (b)'s sentences and ICD-05 section 3.11 say what now runs; `simulation/twin/test_icd.py` still passes.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The third re-measure in `calibrate.Job.check` that is not judged (sim, proposed in T-0293)
- The station calibration (T-0295)

Created by R-20261222-1700-reviewer (2026-12-22) from T-0293's review.
