---
id: T-0368
title: Give the as-built wall a tray seat error in Z, and say whether a calibration check judges its last reading
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [simulation/twin/as_built.py, lanes/sim/findings/T-0368.md]
claimed_by: R-20261227-0456-worker-T-0368
---

## Goal

`as_built.py` can put a tray back higher or lower than it last sat, so the service's tests of a re-seated tray (T-0339, T-0346, T-0347) stop shifting
touches by hand. The open question about `calibrate.Job.check` has an answer.

## Context

- Review notes of T-0339 ("a tray seat error in Z in `as_built.py`: the tests shift the touches by hand until then"), T-0346 and T-0347
- `lanes/app/findings/T-0339.md`, section on the tests; TH-Y3 in `lanes/qa/thresholds.md` (±0.5 mm, `[assumed]`)
- Review note of T-0293: `calibrate.Job.check` measures a pocket three times and does not judge the last reading; the line is in `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] `as_built.py` takes a seat error in Z for each tray, drawn anew at each seating within a stated range, off by default so no existing seed changes.
- [ ] The hand-shifted touches in the service's tests for T-0339, T-0346 and T-0347 use it; each test's outcome is unchanged, or the finding says why not.
- [ ] `calibrate.Job.check`'s third reading: the finding says whether leaving it unjudged is intended, with the line of ICD-03 section 6 (b) that
      decides it. If it is a defect, a proposed task for `app`; do not change the job here.
- [ ] `sim twin` and `service` green. Evidence tags; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Changing TH-Y3 (`qa`); the soak tables of `STATE_MACHINE.md`.

Sources: review notes T-0293, T-0339, T-0346, T-0347.

Created by R-20261223-1241-synthesizer (2026-12-23) from the review notes named above.
