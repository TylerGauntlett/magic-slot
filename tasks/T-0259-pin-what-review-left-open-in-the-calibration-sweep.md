---
id: T-0259
title: Pin what review left open in the calibration sweep: the station's 1.0 mm bar and the figures past the limits
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [simulation/twin/test_calibration.py, simulation/twin/calibrate.py, lanes/sim/findings/T-0259.md]
claimed_by: R-20261211-0114-worker-T-0259
---

## Goal

The calibration tests fail when the method gets worse anywhere review looked, not only where a seed happens to land.

## Context

- `sync/runs/R-20261210-2348-synth.md` (review of #287) and `lanes/sim/findings/T-0216.md`.
- `judge()`'s station assert `< 1.0`: at pocket print sd 0.15 the station reaches 1.022 mm on one of 50 walls (review reproduced it); the test passes because the case runs 16 seeds. Pin the magnitude at which the station's bar stops holding, as `LIMITS` does for the 0.5 mm bar, or change the bar and tell qa.
- The `LIMITS` test's failing side asserts only `over >= 1`: the first-fails figures (0.552 at touch sd 0.080, 0.553 at give ±1.2, 0.707 at sd 0.100, all `[computed from assumed]`) are not held.
- Skipping `set_pocket_offset` in `calibrate.Job` fails two tests but not the 0.5 mm bar, because the bar judges `rec.offsets`, not what the twin was told.
- `NEAR_MM` and `NEAR_STATION_MM` carry no evidence tag.
- T-0245 also edits the twin; T-0226 ports the job into the service: keep `Job`'s interface as T-0216 left it.

## Acceptance criteria

- [ ] The station's bar has a pinned last-holds and first-fails pair over at least 48 walls, or a changed bar with the reason; the finding tells qa the figure.
- [ ] The failing side of `LIMITS` holds each figure within a stated band, and a planted 10 % worsening of the method fails it.
- [ ] The 0.5 mm bar is judged on the offsets the twin holds after the job, so skipping `set_pocket_offset` fails the bar itself (plant it).
- [ ] `pytest simulation/twin` and `pytest simulation/e2e` pass; the default twin is unchanged. Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- A random "No trigger" during calibration, `E_HEAD_DOWN` after `TRAY_RELEASE`, level offsets from land touches (sim, proposed).

Created by R-20261210-2348-synth (2026-12-11).
