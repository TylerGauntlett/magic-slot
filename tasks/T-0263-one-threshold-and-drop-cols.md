---
id: T-0263
title: Give _GOTO one threshold for the travel rule and the overshoot, and drop _CC.cols with its replay rewrite
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0224, T-0245]
needs: none
outputs: [simulation/klipper/, simulation/e2e/, docs/interfaces/ICD-03-motion-commands.md, lanes/fw/findings/T-0263.md]
claimed_by: R-20261213-1805-worker-T-0263
---

## Goal

The firmware and the twin decide "is this a track move" the same way, and a variable no macro reads is gone.

## Context

- Review of #291 (T-0224) in `sync/runs/R-20261211-0624-synth.md`: in `simulation/klipper/config/machine.cfg` `_GOTO`, `ruled` uses `> 0.001` and `over` uses `1e-6`; the twin uses `x1 != x0`. With a card held and a target 1e-6 to 0.001 mm left of the cart the firmware would jog 1 mm with the reach out. Not reachable with today's offsets; close it anyway.
- `lanes/fw/findings/T-0224.md`: no macro reads `_CC.cols` any more; `simulation/e2e/replay.py` still rewrites it for three and four columns.
- Review of #293 (T-0245): `simulation/klipper/config/sim-replay.cfg:83` `_SIM_RESTART` zeroes `wall_columns` but not `wall_travel`.
- ICD-03 is at Draft; do not mark it Frozen. T-0249 and T-0260 also edit ICD-03: touch only the lines this needs. `simulation/twin/test_icd.py` reads ICD-03.

## Acceptance criteria

- [ ] One threshold decides both `ruled` and `over` in `_GOTO`, the same as the twin's test; a macro test at a target 0.0005 mm to the left with a card held shows the reach drawn back before the track moves.
- [ ] `_CC.cols` and its rewrite in `replay.py` are gone; `_SIM_RESTART` zeroes `wall_travel`; `sim e2e` passes at two, three and four columns with `KNOWN` empty.
- [ ] `pytest simulation/twin simulation/e2e` pass; `python3 simulation/e2e/coverage.py` leaves no diff; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The twin holding `SET_POCKET_OFFSET` to the starter before a count (T-0264).

Created by R-20261211-0624-synth (2026-12-11).
