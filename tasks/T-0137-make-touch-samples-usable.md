---
id: T-0137
title: Make TOUCH SAMPLES=n usable at the touch noise the thresholds allow
lane: fw
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0109]
needs: none
outputs: [simulation/klipper/config/machine.cfg, docs/interfaces/ICD-03-motion.md, simulation/twin/params.py, lanes/fw/findings/T-0137.md]
claimed_by:
---

## Goal

T-0104 found that `samples_tolerance: 0.05` refuses `TOUCH SAMPLES=3` 21 % of the time at 0.030 mm touch noise and 58 % at 0.050 mm (reproduced in review), the band where qa wants the three-sample touch as the cure. Klipper also averages the samples while TH-H2 asks for the median. ICD-03's Verification row is stale too (it says 97 twin tests and five `E_` names; the twin has 244 and six, the service 80).

## Context

- `lanes/sim/findings/T-0104.md` (Impacts → fw, the refusal table)
- `lanes/qa/thresholds.md` (TH-H2, section 5)
- `docs/interfaces/ICD-03-motion.md` sections 1, 3 and Verification; `simulation/twin/params.py` (`SAMPLES_TOLERANCE_MM`)

## Acceptance criteria

- [ ] `samples_result` and `samples_tolerance` chosen so a three-sample touch is refused under 1 % of the time at 0.050 mm sd `[derived from assumed]`, shown with the twin's soak; the alternative (no tolerance, the service judges) as a judgment call
- [ ] ICD-03 section 1 and its Verification row state the new behaviour and the current test counts; the twin's constant follows in the same pull request and `sim twin`, `sim-klipper` and `service` pass
- [ ] What TH-H2 should now say, proposed to `qa` in the finding
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261205-0802-synth from finding T-0104.
