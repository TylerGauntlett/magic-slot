---
id: T-0184
title: Recover from a real firmware shutdown: restart before homing, and test it with the twin's own shutdown instead of a patched one
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0174]
needs: none
outputs: [software/service/, simulation/e2e/, lanes/app/findings/T-0184.md]
claimed_by: R-20261210-1501-worker-T-0184
---

## Goal

Since T-0100 the twin can enter a real shutdown: the card is dropped, nothing is homed, and every command including `HOME` is refused until `firmware_restart()`. The service's tests fake a shutdown with a patched `MotionError("shutdown")` and its recovery calls `HOME` alone, which a real Klipper would refuse. Make recovery restart first, read the firmware state through the link, and prove it with injected failures.

## Context

- `lanes/sim/findings/T-0100.md`; `simulation/twin/README.md` 'Failures on demand and shutdown'; `twin.fail_next(name, T.LOST_COMMS)`, `fail_next("home", T.HOME_NO_TRIGGER)`, `state`, `firmware_restart`, `emergency_stop`
- `software/service/test_pickplace.py:466` and `:582` (the patched shutdowns); `software/service/motion.py:95-99`: `state`, `firmware_restart` and `emergency_stop` are not in `LINKED`, so a link failure on them is not wrapped as `link_lost`
- ICD-03 section 2 lists four firmware states (`ready`, `startup`, `error`, `shutdown`); the twin models two. T-0156's six FAULT causes
- Depends on T-0174 because both edit `pickplace.py` and the e2e suite: build on what has merged. Trap: `wait()` can consume a failure queued for `park` (`twin.py:746`)

## Acceptance criteria

- [ ] Recovery from a shutdown calls the restart, waits for `ready`, then homes; a test using `fail_next(..., T.LOST_COMMS)` at each step of filing and retrieving ends in FAULT and then recovers, with the catalog matching the twin
- [ ] A failed `HOME` (`fail_next("home", ...)`) ends in `home_failed` without any patching
- [ ] `state`, `firmware_restart` and `emergency_stop` go through the link and a failure on them is `link_lost`
- [ ] `pytest software` and `simulation/e2e` stay green; if ICD-03 or ICD-04 must say more about restart, the line is proposed to its owner or changed with its text test in the same PR
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Changing the twin (sim)
- The real async service

Created by R-20261206-0448-synth (2026-12-06).

## Amendment (R-20261209-1540-synth, 2026-12-09)

- From T-0150 (merged): ICD-04 now names a `stopped` fault cause: `POST /stop` leaves `FAULT (stopped)`, cleared by a person, then a firmware restart, home and re-check. The service has no stop path yet. If it fits this task build it with the shutdown handling; otherwise propose it (the retrieved tray's three states, the cover-loop read, the full-tray checks and the checkout and write-off rows are proposed in the app inbox).
