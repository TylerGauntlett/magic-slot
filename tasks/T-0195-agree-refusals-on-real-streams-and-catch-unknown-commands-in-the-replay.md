---
id: T-0195
title: Make the suite refuse and fail more ways, show Klipper agreeing on the refusals, and catch an unknown command inside a macro
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [simulation/e2e/, simulation/klipper/replay.py, simulation/klipper/bad-stream.gcode, .github/workflows/sim-e2e.yml, lanes/sim/findings/T-0195.md]
claimed_by: R-20261210-1758-worker-T-0195
---

## Goal

The end-to-end check exercises the refusals and Klipper errors it now lists as uncovered, and the Klipper replay shows the firmware refusing what the twin refuses, so G2's first criterion rests on more than accepted commands.

## Context

- `simulation/e2e/COVERAGE.md` (58 of 94 items; of ICD-03 only `E_NOT_HOMED` and `no_trigger` are covered); `lanes/sim/findings/T-0175.md` and `T-0176.md`
- From the review of T-0175: every recorded answer is `TWIN=ok`, so refusal agreement is shown only by the bad stream; `_SIM_PROBE_ERROR`, `_SIM_HOME_FAILED` and `_SIM_IDLE` never run in any stream; `replay.py:150-163` collects only ERROR and WARNING lines while Klipper is believed to report "Unknown command" at INFO, so an unknown command inside a `machine.cfg` macro body might pass and the branch at `:177` be dead `[reviewer's recollection of Klipper's source: test it first]`; klippy's return code is not checked (`:204-206`); `stream.py:15-16` documents a `TWIN=-` that is never written
- From the review of T-0176: the COVERAGE row for Klipper error `home_failed` says no although that scenario runs (the wrapper files the twin's raw error under `no_trigger`); the PARK row cites a test that never sends PARK (the twin's own idle park); `coverage.py` runs the suite a second time in CI
- T-0177 (three columns only), T-0169 (`MEASURE_WALL`) and the fw + sim removal of `TRAY_RELEASE` are other tasks: leave those rows uncovered

## Acceptance criteria

- [ ] A stream with an unknown command inside a macro body fails the replay, shown in `bad-stream.gcode` or a second self-test; klippy's return code is checked
- [ ] At least the remaining `E_` refusals a healthy service can meet and the Klipper errors `home_failed` and a shutdown with `firmware_restart` run in the suite with an asserted outcome; where the twin refuses, the replay shows Klipper refusing the same command for the same reason
- [ ] `COVERAGE.md` is regenerated, its `home_failed` and PARK rows are right, and the count is stated in the finding; `sim e2e` is green on the pull request
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Other wall widths and column numbering (T-0177); service jobs for park and calibration (app, proposed)

Created by R-20261206-0922-synth (2026-12-06).

## Amendment (R-20261209-0410-synth, 2026-12-09)

- From T-0122's review: no end-to-end scenario asserts the carried-card travel rule (the replay only checks that Klipper accepts the streams; `test_macros.py` and the twin's `test_travel_rule.py` hold it). One scenario that fails if a carried card crosses the track forward of the line would close that.
