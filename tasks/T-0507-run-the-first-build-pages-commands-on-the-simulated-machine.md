---
id: T-0507
title: Run the commands of the first-build page on the simulated machine, as they are printed
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [software/service/moonraker_live/, simulation/klipper/, human/bench/B-007-first-build.md, lanes/sim/findings/T-0507.md]
claimed_by: R-20261229-1941-worker-T-0507
---

## Goal

`human/bench/B-007-first-build.md` has Tyler paste shell lines into the Pi while the real machine moves: the `gc` and `ask` helpers ("You need"), the ten-minute run of the cart with the pump on (step 3.4) and
its second pass with `SET_VELOCITY_LIMIT`, the cover question (step 2.4) and the calibration read-out (step 3.3). Only step 3.3's was run, on a made-up record; step 3.4's was read against `machine.cfg`. A typo or a macro that
refuses would be met with the machine running. Let CI run them as the page prints them.

## Context

- `lanes/qa/findings/T-0481.md`, "Evidence" and "Proposed next tasks"
- `software/service/moonraker_live/` (workflow `service moonraker`): a real Moonraker over Klipper on the simulated board, which the helpers' two addresses need; `simulation/klipper/run.sh` (`sim-klipper`) has no Moonraker
- `.github/workflows/fw-pi-install.yml` since T-0480: how the commands of `SETUP.md` steps 4.1 to 4.4 are taken from the page and run
- `lanes/sys/check_trigger_paths.py`: the workflow must start when B-007 changes

## Acceptance criteria

- [ ] CI takes the helper lines and step 3.4's lines out of B-007 itself (no copy) and runs them against the simulated board, with a smaller count than 110 where the time needs it and with `systemctl` stubbed or left out (say which). It fails if the
      loop prints anything but one line of `{"result": "ok"}` answers, or if a macro refuses.
- [ ] The second pass (`ACCEL=1500` after `MEASURE_WALL`) runs too, and the check shows the limit was in force, and what puts it back to 1,000 afterwards.
- [ ] Step 2.4's `ask gcode_button%20cover_loop` answers `RELEASED` closed and `PRESSED` open; step 3.3's snippet reads the service's real `/api/v1/calibration` answer.
- [ ] The finding says how long 110 round trips take on the simulated clock; if it is not about ten minutes, B-007 step 3.4 is corrected (count or words).
- [ ] A planted typo in one command turns the check red. The workflow stays inside its time limit. Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The fuse, slipping, heat: only the machine shows them. New macros in `machine.cfg` (propose them to `fw`).

Created by R-20261229-0004-reviewer (2026-12-29) from T-0481 (#717): a criterion's lines that no check runs.
