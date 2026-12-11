---
id: T-0264
title: Make the twin and the firmware agree on SET_POCKET_OFFSET before a wall count, and tidy the calibration pins
lane: sim
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0224, T-0245, T-0259]
needs: none
outputs: [simulation/twin/, simulation/e2e/, lanes/sim/findings/T-0264.md]
claimed_by:
---

## Goal

No command is answered differently by the twin and the firmware before `MEASURE_WALL`, and the calibration pins state the figures the code computes.

## Context

- `lanes/fw/findings/T-0224.md` and the review of #291: the firmware takes `SET_POCKET_OFFSET` ids up to 48 before a count (T-0224's call); the twin takes only its own wall's. `CAL_TOUCH` beyond the wall now answers `E_UNKNOWN_POCKET beyond …` in the firmware; T-0245's twin answers `E_BAD_PARAMETER outside the reach` beyond the starter. The two were written in the same hour against each other's old state: read `machine.cfg` on `main` and make the twin follow it, with an e2e stream that the Klipper replay checks.
- Review of #295 (T-0259) in `sync/runs/R-20261211-0624-synth.md`: `PAST` pins 0.707 where the code computes 0.706; `STATION_LIMIT` quotes 1.022 where it computes 1.021; the finding's "2 of 50" is 2 of 48; the station's bar is pinned on the pocket-print axis only (at touch sd 0.080 it reads 0.918, at 0.100 1.162, neither held).
- Review of #290: `simulation/e2e/coverage.py:288` says ICD-04 "is held by its own contract test"; that test holds the document to `openapi.yaml`, not the service.
- `simulation/e2e/test_wall_calibration.py:41` still passes `rec` to `errors()`, which ignores it.

## Acceptance criteria

- [ ] An e2e stream sends `SET_POCKET_OFFSET` and `CAL_TOUCH` beyond the starter before a count and beyond a measured wall; twin and Klipper replay give the same answer, name and text.
- [ ] The pins read 0.706 and 1.021; the station's bar has a last-holds and first-fails pair on the touch axis too, `[computed from assumed]`.
- [ ] `coverage.py`'s ICD-04 line says what the test holds; `COVERAGE.md` regenerated.
- [ ] `pytest simulation/twin simulation/e2e` pass; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- A random "No trigger" during calibration, `E_HEAD_DOWN` after `TRAY_RELEASE`, level offsets from land touches (sim, proposed).

Created by R-20261211-0624-synth (2026-12-11).
