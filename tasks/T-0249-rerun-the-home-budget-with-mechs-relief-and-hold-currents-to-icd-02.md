---
id: T-0249
title: Re-run the home over-travel budget with mech's 0.37 mm relief, restate ICD-03's speed ceiling, and hold the driver currents to ICD-02
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/fw/home_overtravel.py, docs/interfaces/ICD-03-motion.md, simulation/klipper/driver_currents.py, simulation/klipper/test_macros.py, lanes/fw/findings/T-0249.md]
claimed_by: R-20261213-0753-worker-T-0249
---

## Goal

ICD-03's statement of how fast `HOME` may approach the ceiling agrees with ICD-01's budget as T-0198 wrote it, and a wrong motor current cannot pass CI by being wrong in the pin file and its comment together.

## Context

- `lanes/mech/findings/T-0198.md`: relief under a bin is 0.37 mm (flatness 0.1, tilt 0.07, sag 0.15, roll 0.05), replacing the 0.3 fw assumed. Review ran `home_overtravel.max_speed()` with it: 18.66 falls to 12.57 mm/s. ICD-03 line 205 ("Z first approach at most 18 mm/s") and line 422 are out of date. The configured 10 mm/s still holds; no config change is expected.
- `lanes/fw/findings/T-0201.md` and its review (`sync/runs/R-20261210-2205-synth.md`): `simulation/klipper/driver_currents.py` holds the pin file only to its own comment line; setting the lift to 0.337 in both the value and the comment passes. ICD-02 section 2 states the figures (track 0.8 A run, 0.4 A hold; reach 0.49 A; lift 0.306 A).
- ICD-03 line 368 says 546 twin tests; the count is a dated snapshot and is 618 passed, 2 skipped today.
- T-0224 also edits `machine.cfg` and ICD-03: merge `main` before you push. The polarity check in `check_pins.py` is check 9 (T-0244).

## Acceptance criteria

- [ ] `home_overtravel.py` takes mech's relief from one place (ICD-01 or `lanes/mech/lift_tolerance.py`, not a retyped constant) and prints the speed ceiling; ICD-03 section 5 and the change log give that figure with its tag, and `test_macros.py` or the script fails if `machine.cfg`'s first approach exceeds it.
- [ ] `driver_currents.py` reads ICD-02 section 2's current for each driver and fails when Klipper's setting differs from it; its self-test catches a current wrong in both the pin file and its comment.
- [ ] ICD-03's snapshot counts in section 7 are re-read from the commands beside them.
- [ ] `simulation/klipper/run.sh` passes in CI; every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Changing ICD-01 or ICD-02 (propose it).
- One-sided arrival (T-0224).

Created by R-20261210-2205-synth (2026-12-10).

## Amendment (synthesizer R-20261211-0948-synth, 2026-12-11)

T-0229 (merged) charges `MEASURE_WALL` as the macro runs it: about 18 / 49 / 80 s at two, three and four columns `[derived from assumed]` (`simulation/twin/TIMES.md`), not 12 / 31 / 50 s. Since this task edits ICD-03 anyway, add:

- [ ] ICD-03 line 45 and `machine.cfg` lines 706 to 707 state the count's time as `TIMES.md` does, or the macro is made faster (the finding names two cheap cuts: one `M400`, or a 1.0 mm step) and both say the new figure.
- [ ] ICD-03 lines 375 and 409 no longer say the twin has no cover loop.
