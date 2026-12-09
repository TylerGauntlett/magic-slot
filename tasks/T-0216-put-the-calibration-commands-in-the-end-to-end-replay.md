---
id: T-0216
title: Put CAL_TOUCH and SET_LEVEL_OFFSET in the end-to-end stream and replay one calibration in Klipper
lane: sim
phase: F1
status: todo
priority: 2
model: opus
depends_on: []
needs: none
outputs: [simulation/e2e/, simulation/twin/test_calibration.py, simulation/twin/calibrate.py, lanes/sim/findings/T-0216.md]
claimed_by:
---

## Goal

T-0131 gave the twin both calibration commands and a calibration job, but `simulation/e2e/stream.py` has no G-code for them, so real Klipper never sees one (the gap T-0128's review named and T-0131's amendment asked for). Add them and replay one calibration scenario. Review of #235 also found the 0.5 mm sweep holds each unknown only at its first magnitude: widen it or state the limit.

## Context

- `lanes/sim/findings/T-0131.md`, `sync/runs/R-20261209-1540-synth.md` (review of #235)
- `simulation/twin/calibrate.py`, `simulation/twin/test_calibration.py`, `lanes/fw/calibration_sim.py`
- `simulation/e2e/COVERAGE.md` (lists both commands as "no"), `lanes/app/findings/T-0150.md` (Impacts → sim)
- T-0177 and T-0195 touch the same suite: build on what has merged

## Acceptance criteria

- [ ] `stream.py` writes `CAL_TOUCH` and `SET_LEVEL_OFFSET`; one scenario runs `calibrate.Job` on a twin built with errors and Klipper accepts every command of it in `sim e2e`; `COVERAGE.md` shows both commands covered
- [ ] The sweep in `test_calibration.py` includes `calibration_sim.py`'s harder magnitudes and its shift ±3.5 case. Review measured 0.66 mm at touch sd 0.100 and 0.55 mm at give ±1.2 `[computed from assumed]`: either the method holds 0.5 mm there, or the test pins the magnitude at which it stops holding and the finding says so to `fw` (T-0210) and `qa`
- [ ] The 0.5 mm bar is asserted before, or independently of, the station's 1.0 mm assert (`:233`), so a mutation trips the bar itself; the share of walls allowed to stop (`:240`, half) is justified or lowered; the bin-fit judgment call has a test that fails when the fit is removed
- [ ] `coverage.py:247` and `COVERAGE.md:101` call `POST /stop` "Stop now", not "(emergency stop)" (ADR-0025); `coverage.py:248` no longer says a contract test comes from T-0150 (it is T-0219's)
- [ ] Twin, end-to-end and service suites pass; the default twin is unchanged
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- ICD-03 section 6 (b)'s wording (fw, T-0210)
- The service's calibration job (app, proposed)
- Anything another lane owns: propose it in the finding.

Created by R-20261209-1540-synth from finding T-0131 and the reviews of #235 and #238.
