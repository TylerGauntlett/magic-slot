---
id: T-0245
title: Serve `wall_columns` from the twin, hold the starter until `measure_wall`, and forget the count on a restart
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [simulation/twin/, simulation/e2e/, software/service/motion.py, lanes/sim/findings/T-0245.md]
claimed_by: R-20261211-0036-worker-T-0245
---

## Goal

The firmware allows only the two-column starter until `MEASURE_WALL` has run and forgets its count on any restart; the twin does neither, so the service carries two stand-ins for it (T-0233, T-0235). Make the twin behave as the firmware does and delete the stand-ins.

## Context

- `lanes/app/findings/T-0235.md` and `lanes/app/findings/T-0233.md` (Impacts on sim); `software/service/motion.py` patches a `wall_columns` read onto `Twin` only if the attribute is absent
- `simulation/klipper/config/machine.cfg`: `_CC.wall_columns`, the starter-only bound before a count (T-0223), `MEASURE_WALL`
- Proposed three runs running: the twin holds the starter until `measure_wall` and forgets on `power_loss` and `firmware_restart`
- Twin clock for the count is 13 / 20 / 26 s against the firmware's 12 / 31 / 50 s (T-0229 takes the clock; do not change it here)
- This task may delete the stand-in in `software/service/motion.py` (app's file) and nothing else there

## Acceptance criteria

- [ ] `Twin` serves `wall_columns` (0 before a count and after `power_loss`, `firmware_restart` and `shutdown` then restart; the measured count after `measure_wall`)
- [ ] A move to a pocket beyond the starter before a count is refused by the twin with the firmware's own error name; a test shows the twin and Klipper refusing the same stream
- [ ] The stand-in in `software/service/motion.py` is gone and `pytest software` passes unchanged otherwise
- [ ] `pytest simulation/twin` and `pytest simulation/e2e` pass; `COVERAGE.md` is current; `sim e2e` replays every stream with nothing allow-listed
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The count's clock (T-0229)
- The cover loop in the twin (sim, proposed)
- Comparing twin and catalog by `card_option` (sim, proposed)

Created by R-20261210-1827-synth (2026-12-10).
