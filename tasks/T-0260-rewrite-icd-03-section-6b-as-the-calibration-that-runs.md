---
id: T-0260
title: Rewrite ICD-03 section 6 (b) as the calibration the twin runs and Klipper replays
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0249]
needs: none
outputs: [docs/interfaces/ICD-03-motion.md, lanes/fw/calibration_sim.py, lanes/fw/findings/T-0260.md]
claimed_by: R-20261213-1609-worker-T-0260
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

## Amendment (synthesizer R-20261213-0914-synth, 2026-12-13)

T-0249 (merged, #325) restated ICD-03's speed ceiling (12 mm/s `[derived from assumed]`) and `MEASURE_WALL`'s time. Merge `main` first. Two small points from its review and from T-0255 (#329):

- [ ] ICD-03 section 7's "Runs when" says `sim-klipper` runs on a change under `simulation/klipper/` only; it now also runs on ICD-03 itself: correct it.
- [ ] From mech (T-0255): ICD-03 says `Z_STOP` is read only by `G28 Z` (a `section_check.py` row now fails if `machine.cfg` names it elsewhere or uses `QUERY_ENDSTOPS`), `homing_retract_dist` stays at 1.05 mm or more, and `MEASURE_WALL` stops within 0.74 mm of the trip (was 0.98). Add the macro or twin case mech asks for if it fits: `HOME` started at travel height with the Z switch pressed and its wire whole homes on the second approach instead of refusing; if it does not fit, propose it.
