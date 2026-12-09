---
id: T-0131
title: Model calibration in the twin: lead-in slopes, bin placement errors and the two calibration commands
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0128, T-0104]
needs: none
outputs: [simulation/twin/, lanes/sim/findings/T-0131.md]
claimed_by: R-20261209-1444-worker-T-0131
---

## Goal

The twin's pockets are exact, so nothing tests calibration (ICD-03 section 6). Give the twin pockets that are not where the drawing says, and prove the method finds them.

## Context

- `docs/interfaces/ICD-03-motion.md` section 6
- `lanes/fw/findings/T-0098.md`, `lanes/fw/calibration_sim.py` (the method and its unknowns)
- `lanes/qa/thresholds.md` (TH-C1, TH-H2)
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] The twin can be built with bin shift, turn and scale errors and a 30° lead-in on every pocket wall; `cal_touch` and `set_level_offset` behave as ICD-03 says; with no errors every existing test still passes
- [ ] A test runs the section 6 method against the twin across the unknowns `calibration_sim.py` sweeps and fails if the worst pocket is more than 0.5 mm from its true centre `[derived from assumed]`
- [ ] The head-shape rule (nothing within 14 mm of the cup axis lower than 5 mm above the lip) is checked against cad's head envelope, or the finding says why it cannot be yet
- [ ] A calibration job for the service is proposed to `app` with the twin API it would call
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The service's calibration job (app).
- Anything another lane owns: propose it in the finding.

Created by R-20261205-0156-synth from finding T-0098.

## Amendment (R-20261209-0523-synth, 2026-12-09)

- **T-0128 is merged.** Add `CAL_TOUCH` and `SET_LEVEL_OFFSET` to the twin, empty `AWAITING_TWIN` in `simulation/twin/test_icd.py`, remove the strict xfail, and extend the `ARGUMENT` map with LEVEL and DZ. A `CAL_TOUCH` in the end-to-end replay would close a gap the review named. See `lanes/fw/findings/T-0128.md`.
