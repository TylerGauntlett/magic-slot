---
id: T-0390
title: Calibrate the wall again when the firmware has counted a stall of the track motor
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0369]
needs: none
outputs: [software/service/, simulation/twin/, docs/interfaces/ICD-03-motion.md, docs/interfaces/ICD-04-service-api.md, docs/interfaces/ICD-05-data-model.md, lanes/app/findings/T-0390.md]
claimed_by: R-20261224-1021-worker-T-0390
---

## Goal

A jam that stalls the track motor can turn the cart bridge by up to 0.8 mm at the front row `[derived from assumed: finding T-0336]`, and no height shows it. Since
T-0369 the firmware counts such stalls in `track_slips`; nothing reads the number. The service reads it and stops placing cards by a calibration that is in doubt.

## Context

- `lanes/fw/findings/T-0369.md` (Impacts: app, sim); ICD-03 section 2 (`track_slips`), section 4 ("A stalled track motor"), section 6 (a) row b
- `software/service/moonraker.py` (reads `save_variables`), `pickplace.py` `calibration_record` and the restore of T-0323, `wall.py` `to_recalibrate`; ICD-05 section 3.11
- `simulation/twin/twin.py`: has no stall and no `track_slips`; its `HOME_MESSAGES` say `on z` where Klipper says `on stepper_z`
- T-0348: a damaged variables file is moved aside, so the number can go back to 0

## Acceptance criteria

- [ ] The number is kept with each full calibration. Higher than that at the next read: every pocket's calibration counts as lost. Lower or missing: the new number is
      taken and nothing else follows. `null` (firmware in `error`) is "not known". Each has a test.
- [ ] A `HOME` that failed with `No trigger on stepper_x` marks the calibration lost as well, also when the machine is switched off before the next `HOME`.
- [ ] What the machine does then is decided and built: whether it calibrates by itself or asks, whether a running job stops, and what happens to a card on the cup.
      A full calibration takes about 20 minutes `[derived from assumed]`. ICD-04 has the words the person sees.
- [ ] The twin can lose steps on the track, holds `track_slips` as `machine.cfg` does, and words a failed home as Klipper does; a test on it jams the cart in a
      job and ends with every pocket calibrated again and no card misplaced.
- [ ] `service`, `sim twin`, `sim e2e` and `sim pi parity` pass; ICD-03's "The service does not read it yet" goes.
- [ ] Finding written with evidence tags, Impacts (docs: what the guide says after a jam), Proposed next tasks and Judgment calls.

## Out of scope

- The same count for the lift (proposed in T-0369, waits on the ceiling switch's measured spread). Any change to `machine.cfg`.

Created by R-20261224-0006-reviewer (2026-12-24) from review of T-0369 (#479).
