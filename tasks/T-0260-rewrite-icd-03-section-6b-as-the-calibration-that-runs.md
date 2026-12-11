---
id: T-0260
title: Rewrite ICD-03 section 6 (b) as the calibration the twin runs and Klipper replays
lane: fw
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0249]
needs: none
outputs: [docs/interfaces/ICD-03-motion.md, lanes/fw/calibration_sim.py, lanes/fw/findings/T-0260.md]
claimed_by:
---

## Goal

ICD-03 describes one calibration procedure, the one that runs: today section 6 (b)'s opposite-wall centring cannot run (T-0210), `lanes/fw/calibration_sim.py` says a second thing and the twin's `calibrate.py` a third, which is the one replayed through Klipper (T-0216). ICD-03 cannot be marked ready for the G2 freeze until this is one statement.

## Context

- `lanes/sim/findings/T-0216.md` (Impacts → fw): the method needs the left-wall read of the second pocket, the 0.2 mm step rule at a drawn joint, `MEASURE_WALL` before `CAL_TOUCH`, and holds 0.5 mm only up to touch sd 0.070 and unequal give ±0.9 `[computed from assumed]`; four columns stop at 0.75 mm joints and on 18 of 24 built walls at ±0.45 against `max_offset` ±3.0.
- `lanes/fw/findings/T-0210.md`; `simulation/twin/calibrate.py`; `simulation/e2e/stream.py` (the three calibration streams).
- T-0249 and T-0224 edit ICD-03 too (hence `depends_on`): merge `main` before you push. `simulation/twin/test_icd.py` reads ICD-03: change document and twin together, or propose the twin's side to sim.
- T-0226 (app) ports the job into the service and may move who sends `MEASURE_WALL`.

## Acceptance criteria

- [ ] Section 6 (b) states the procedure `calibrate.Job` runs, command by command, with its limits and tags; nothing in ICD-03 describes a centring that cannot run.
- [ ] `calibration_sim.py` either agrees with the twin's figures within a stated band (a test shows it) or is retired with a pointer.
- [ ] The four-column case (stops at joints of 0.75 mm) is stated as a limit with what would lift it (`max_offset`, or B-006's measured joints), and the finding says whether fw now marks ICD-03 ready.
- [ ] `pytest simulation/twin/test_icd.py` and `simulation/klipper/run.sh` (CI) pass. Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Changing the twin's method (sim). The service's job (T-0226).

Created by R-20261210-2348-synth (2026-12-11).
