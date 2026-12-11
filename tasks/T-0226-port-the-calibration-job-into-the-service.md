---
id: T-0226
title: Port the calibration job into the service and close the three gaps in how a changed wall is checked
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0170]
needs: none
outputs: [software/service/, docs/interfaces/ICD-04-service-api.md, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0226.md]
claimed_by: R-20261211-0806-worker-T-0226
---

## Goal

T-0170 (#253, merged, partly met) lets the service count the columns, but its calibration is a stand-in that does nothing by default, and review found three places where the service does less than ICD-04 says. Replace the stand-in with a real calibration job and close the three gaps.

## Context

- `sync/runs/R-20261209-2207-synth.md` (review of #253): defects 1 to 5
- `lanes/app/findings/T-0170.md` (judgment call "Calibration is a stand-in callable"; Proposed next tasks, last item)
- `simulation/twin/calibrate.py` (`Job`, T-0131) and `lanes/sim/findings/T-0177.md`: offsets carry the joints' errors and the job stops naming the pocket when a fitted offset passes ±3.0
- T-0210 (fw) is revising ICD-03 section 6 and T-0216 (sim) the calibration sweep: build on what has merged, and name what you assumed of the rest

## Acceptance criteria

- [ ] The service's calibration job (ported from `simulation/twin/calibrate.Job`, driving `CAL_TOUCH` and `SET_LEVEL_OFFSET` through the motion port) replaces the stand-in; a test runs it against the real twin at 2, 3 and 4 columns
- [ ] A column found by the start-up count or at a job's first cycle starts `check_columns` by itself, as ICD-04 says ("after a count that added or brought back a column"), not only on `cover_closed`
- [ ] The pockets to re-check (the third pocket column before a new column) are derived each time `check_columns` runs, so a refusal, a re-home or a restart cannot lose them; the test `test_a_refusal_while_checking…` fails on the old behaviour
- [ ] `ask_which` is derived from the catalog (pockets suspect `wall_changed`), so it survives a restart; a test restarts the service between the question and the answer
- [ ] `REMAINDER_MM`'s tag agrees with the finding's (`[assumed]`, B-006); the empty loop at `wall.py:210` and the unused `absent` are gone
- [ ] `pytest software` and `simulation/e2e` pass
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Reading the cover loop's edges from the firmware (app, proposed)
- The planner reading the wall from the catalog (app, proposed)

## Amended by R-20261210-2348-synth (2026-12-11)

- From T-0216 (merged; `lanes/sim/findings/T-0216.md`): `calibrate.Job.run` now sends `MEASURE_WALL` after its `HOME` (decide whether the service's homing helper should instead, C-1017); `fit_bin(…, far, joints)` and `Job.far` are new; store touched floors in the floor table (otherwise 7 to 27 pockets are marked suspect `[computed from assumed]`) and decide a rule for `None` floors (a floor past `CAL_TOUCH`'s bound keeps the drawing's figure, C-1018).
