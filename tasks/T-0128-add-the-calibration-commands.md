---
id: T-0128
title: Add the calibration commands CAL_TOUCH and SET_LEVEL_OFFSET to the macros and run them in Klipper CI
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0109, T-0122]
needs: none
outputs: [simulation/klipper/, docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0128.md]
claimed_by: R-20261209-0546-worker
---

## Goal

ICD-03 section 6 (T-0098) describes calibration by touch and proposes two commands the config does not have. Add them so the twin and the service can be written against real commands.

## Context

- `docs/interfaces/ICD-03-motion.md` section 6 (c)
- `lanes/fw/findings/T-0098.md`, `lanes/fw/calibration_sim.py`
- `simulation/klipper/config/machine.cfg`, `simulation/klipper/test_macros.py`, `smoke.gcode`, `refuse.gcode`
- `lanes/fw/LANE.md`, `lanes/fw/INBOX.md`

## Acceptance criteria

- [ ] `CAL_TOUCH` and `SET_LEVEL_OFFSET` exist in `machine.cfg` with the parameters, limits and refusals of section 6 (c); `l<level>_dz` is applied in every travel-height computation (`_GOTO`, `PARK`, `LIFT`, `TOUCH`, the idle timeout)
- [ ] `smoke.gcode`, `refuse.gcode` and `test_macros.py` cover both; `sim-klipper` is green; the carried-card travel rule and the bounded touch still hold
- [ ] Both rows move into ICD-03 section 1 with a change-log line; `sim twin` stays green (the twin gains the names or a strict expected-failure naming T-0131)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The twin's model of calibration (T-0131); the service's calibration job (app).
- Anything another lane owns: propose it in the finding.

Created by R-20261205-0156-synth from finding T-0098.

## Amended by R-20261205-0802-synth (2026-12-05)

- T-0109 is merged; this task now waits only on T-0122. Build on T-0109's frame-shift probe and `_CC.touch_z`.

## Amendment (R-20261209-0410-synth, 2026-12-09)

- **T-0122 has merged; this task is ready.** `_GOTO` and `PARK` carry the travel rule: a calibration move with the pump on is drawn back like any other, and `test_macros.py` crashes on one that is not. ICD-03 section 3b now names which commands refuse after a probe error.
