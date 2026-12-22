---
id: T-0293
title: Close what review left in ICD-03 section 6: the last column's +X wall, Restore, the times, and a check that holds its figures to the code
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-03-motion.md, lanes/fw/calibration_sim.py, simulation/klipper/test_macros.py, simulation/twin/test_icd.py, lanes/fw/findings/T-0293.md]
claimed_by: R-20261222-1507-worker-T-0293
---

## Goal

ICD-03 section 6 (b) says only what the calibration job does, and a test fails when the section's figures and the code part.

## Context

- `lanes/fw/findings/T-0260.md` and its "Review note"; `docs/interfaces/ICD-03-motion.md` section 6; `simulation/twin/calibrate.py`; `software/service/calibration.py`.
- Review changed six figures in the section's prose (eight touches to six, 0.8 to 0.6, four readings to three, 0.5 to 0.4, the start points, the refusal code) and no test went red; `CHECK_MM` 0.5 → 0.8 and the service's `TRAY_READS` 4 → 3 also passed.
- T-0263 edits ICD-03 and `machine.cfg` too: merge `main` first.

## Acceptance criteria

- [ ] Step 4 names both walls never sent (the first column's −X and the last column's +X).
- [ ] Restore says what runs today (Verify is not built); the four-column time agrees with `calibration_sim.py --columns 4` (review read 19.5 min against "about 18.5"); the give is ±0.1 everywhere (`as_built.ASSUMED`), not ±0.05.
- [ ] "One bin again" measures *r* from that bin alone today (corrected on review of T-0260): the finding says whether a part run should keep the wall's *r* instead, and if so proposes the app task.
- [ ] A test reads section 6 (b)'s figures (touch counts, tolerances, readings, the refusal code) and fails when the twin's or the service's constants differ; `CHECK_MM` and `TRAY_READS` are held by a test.
- [ ] A `HOME` case with the Z switch pressed at the start is in `simulation/klipper/test_macros.py` and replays on Klipper v0.14.0.
- [ ] `calibration_sim.py --compare` runs in a CI job or the finding says why not; its docstring names the three ways the ICD names.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Levels after floors (app, proposed); a per-rack X offset (fw, proposed, after B-006); re-pinning the twin's `LIMITS` (sim, proposed).

Created by R-20261213-1623-synth (2026-12-13).
