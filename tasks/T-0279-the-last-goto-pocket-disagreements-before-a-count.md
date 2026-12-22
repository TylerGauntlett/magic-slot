---
id: T-0279
title: Make the twin and the firmware give the same answer to GOTO_POCKET with the head down or at a station id, and pin the bare refusal texts locally
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [simulation/twin/, simulation/e2e/, simulation/klipper/, lanes/sim/findings/T-0279.md]
claimed_by: R-20261222-0644-worker-T-0279
---

## Goal

T-0264 (merged, #310) made `SET_POCKET_OFFSET` and `CAL_TOUCH` agree between twin and firmware before a wall count, by name and by text. Its review, with real Klipper v0.14.0, found two `GOTO_POCKET` cases that still differ and one gap in what the local suites hold.

## Context

- `lanes/sim/findings/T-0264.md`, `simulation/twin/twin.py:611-614, 855, 1165, 1178`, `simulation/klipper/config/machine.cfg:371-377`
- The cases:
  1. `GOTO_POCKET` with the head down and an id outside 1 to 48: the twin answers `E_HEAD_DOWN`, Klipper `E_UNKNOWN_POCKET` (the macro checks the id first). No stream sends it.
  2. `GOTO_POCKET POCKET=7` or `1` (the station's positions): the twin refuses `E_UNKNOWN_POCKET` with the text `"7"`; Klipper carries the move out.
  3. The bare texts of `E_HEAD_DOWN` and `E_NOT_AT_POCKET` are held only by CI's replay; restoring the old text leaves all local twin and e2e tests green.
  4. `python3 simulation/klipper/replay.py --self-test` printed FAIL while the shell saw exit code 0 through a pipe: confirm the exit code and fix it if it is 0.
  5. The replay's `MEASURE_WALL` clock is off by 0.252 s when a `SAVE_VARIABLE` precedes the search, which is why T-0264's scenario parks first; make the clock immune and add the `HOME; SET_POCKET_OFFSET; MEASURE_WALL` stream.
- ICD-03 (the firmware is the contract while the document is Draft); `simulation/twin/test_icd.py` reads ICD-03: change document and twin together. The firmware file belongs to fw: where the firmware should change (case 2 may be one), propose it in the finding and make the twin match what the firmware does today.

## Acceptance criteria

- [ ] Cases 1 and 2 give the same refusal name, text and order in the twin and in the Klipper replay, each with a stream in `simulation/e2e` at two, three and four columns; `KNOWN` stays empty.
- [ ] A twin unit test pins the bare texts of case 3 so a local run fails when one changes.
- [ ] Cases 4 and 5 are closed or shown not to be defects, with the command and its output in the finding.
- [ ] `pytest simulation/twin`, `simulation/e2e`, `software` and `simulation/klipper` pass; `python3 simulation/e2e/coverage.py` regenerated; the finding and run log carry the counts of this run, not an earlier one.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Editing `machine.cfg` or ICD-03 (fw: T-0249, T-0260, T-0263)
- The scratch pockets by column (T-0196)

## Amendment (R-20261214-1504-synth, 2026-12-14)

- **From T-0263 (#344, merged):** `_GOTO` now decides `ruled` with `eps` = 1e-6 mm (the twin's `ARRIVE_EPS_MM`), but `movetime.travel_path` still tests `x1 != x0` exactly. Make it `abs(x1 - x0) > ARRIVE_EPS_MM`, with a twin test at the 0.0005 mm hair-left target that fails on today's code.
