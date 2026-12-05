---
id: T-0104
title: Bring the twin to the motion interface as amended: new commands, error names and heights
lane: sim
phase: F1
status: review
priority: 1
depends_on: []
needs: none
outputs: [simulation/twin/, lanes/sim/findings/T-0104.md]
claimed_by: R-20261205-0211-worker
---

## Goal

ICD-03 changed under the twin (T-0072): four commands the twin lacks, two error names it still raises that no longer exist, and heights that are now negative from a zero at the top. Make the twin speak the interface as written so the service can be moved to it.

## Context

- `docs/interfaces/ICD-03-motion.md` section 3 and its change log; `docs/decisions/ADR-0020-*.md`
- `lanes/fw/findings/T-0072.md`
- `simulation/twin/twin.py` lines 260 and 267 raise `E_NO_TOUCH`; ICD-03 gives `E_NOT_AT_POCKET` at the station and Klipper's own message otherwise
- `simulation/twin/params.py`: `TRAVEL_Z_MM` 160 is stale (ICD-03: 141.3 plus margins)
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] The twin accepts `LIFT`, `TOUCH SAMPLES=n`, `SET_POCKET_OFFSET` and the idle park, or the finding says why one stays out of the twin
- [ ] No error name exists in the twin that ICD-03 does not list, and the reverse; the ICD-text test enforces both directions
- [ ] `TRAVEL_Z_MM` and the Z sign convention match ICD-03, or the difference is proposed to fw with a reason
- [ ] `simulation/twin/README.md` matches; all twin and service suites pass
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1828-synth from the findings merged on 2026-12-04.

## Amended by R-20261204-1903-synth (2026-12-04)

**Do this first, it is one line:** `.github/workflows/sim-twin.yml` triggers only on `simulation/twin/**`, ICD-05 and itself, but the twin's tests read ICD-01 and ICD-03 from their text. Add both to the trigger paths. On `main` today the twin suite is 80 passed, 2 failed, 1 expected failure (the two failures are the missing `set_pocket_offset` and `E_NO_TOUCH`), and the `sim twin` check still shows green because it has not run since ICD-03 changed (found by T-0046). From T-0090: put the second-touch rule with a shared stored touch in the soak, to check `thresholds.md` section 9 at 0.035 to 0.050 mm of touch noise, if it fits; otherwise propose it.

## Amended by R-20261205-0041-synth (2026-12-05)

T-0082 merged (`lanes/sim/findings/T-0082.md`). The "do this first" line is partly done: `sim-twin.yml` now triggers on ICD-03 and `machine.cfg`; **ICD-01 is still missing from its paths**, add it. The two failing `test_icd.py` tests are now marked strict expected-failure naming this task: remove both marks when the twin passes them (a strict mark turns the suite red if you fix the twin and forget). On `main` the twin suite is 94 passed, 3 expected failures. Also from T-0082: make `home()` end at the top level as the firmware does, and keep every command charging its time through `movetime.py`.

- [ ] No `xfail` naming T-0104 is left in `simulation/twin/`

## Amended by R-20261205-0156-synth (2026-12-05)

T-0091 is merged: `test_twin.py` and `test_controller.py` now name the enclosed layout and every test runs under
both defaults (`conftest.py`); build on that. From T-0081: `machine.cfg` ends `HOME` and `PARK` at the top level;
the twin's `home` ends at level 0 and its `park` keeps the level. Bring the twin in line (the collision sweep
follows `machine.cfg`). From T-0096 (ADR-0021 decision 6): add lane `demo`'s collision sweep (T-0081) to the G2
gate list in `lanes/sim/RECORD.md` decision 3, and keep ICD-03's Verification snapshot current when the two
expected failures go. From T-0098: ICD-03 has a section 6 (calibration); its two commands (`CAL_TOUCH`,
`SET_LEVEL_OFFSET`) are proposed there, not in section 1, so the twin does not need them yet (T-0131).
