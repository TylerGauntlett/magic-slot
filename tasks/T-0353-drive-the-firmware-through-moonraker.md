---
id: T-0353
title: Write the motion client that drives the real firmware through Moonraker, tested against Klipper's simulated board
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0341, T-0349]
needs: none
outputs: [software/service/, docs/interfaces/ICD-03-motion.md, .github/workflows/, lanes/app/findings/T-0353.md]
claimed_by: R-20261223-1711-worker-T-0353
---

## Goal

`serve.py --hardware pi` is refused first of all because nothing in the repo talks to Moonraker. When this is done the service's own code homes, counts and
touches through a real Moonraker and a real Klipper with a simulated board, in CI.

## Context

- `software/service/hardware.py` (`MISSING_ON_A_PI`, and what a request thread may read while a command runs); `software/service/motion.py` (`Link`)
- ADR-0008 sections 2 and 3, `MoonrakerMotion`; ICD-03 sections 1 to 3; `lanes/fw/findings/T-0340.md` (Moonraker beside a simulated board in CI)

## Acceptance criteria

- [ ] `MoonrakerMotion` has every command and status read of ICD-03 that `motion.Link` uses, and raises `MotionError` and `LinkError` as ADR-0008 says.
- [ ] A CI job runs it against the installed Moonraker and Klipper's simulated board: home, count or its refusal, a move, a firmware error, an
      emergency stop during a command, Moonraker restarted, no answer. What the simulated board cannot show is listed.
- [ ] The reads a request makes answer from another thread while a command runs, within a stated time.
- [ ] The pocket table comes from one file that the twin reads too, or the finding splits that off as its own task and says what is used until then.
- [ ] The line leaves `MISSING_ON_A_PI`; the program still refuses `pi`, naming what remains.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The Pi's own inputs (tray line, vacuum: ICD-02) and the camera adapter. A real board or Pi.

Created by R-20261223-0609-reviewer (2026-12-23) from review of T-0341 (#429).

## Amendment (R-20261223-0843-reviewer, 2026-12-23)

From T-0352 (merged, #439; `lanes/app/findings/T-0352.md`, Impacts):

- [ ] `emergency_stop` is called from another thread than the one whose command waits for its answer (`Machine.stop_now`), and that command
      then fails; the test's emergency stop has a move in flight on Klipper's simulated board. The finding says what the twin showed otherwise.

## Amendment (R-20261223-1412-reviewer, 2026-12-23)

From T-0359 (#452; `lanes/app/findings/T-0359.md`, Impacts):

- [ ] Stop now pressed while `firmware_restart` is under way, when there may be no Klipper to stop, is run against the real Klipper: nothing moves afterwards and the
      service ends in `fault` (`stopped`). Only the twin has shown it.
- [ ] `vacuum_ok` is read from request threads too (`attention.py`, a fault's `card_held`): it is among the reads that answer while a command runs.

## Amendment (R-20261223-1609-reviewer, 2026-12-23)

From T-0349 (#461; `lanes/app/findings/T-0349.md`, Impacts and "Not shown"):

- [ ] The client holds every request to `motion.timeout_s`, takes `state` and `shutdown_message` from `/printer/info`, and reads Moonraker's own refusal while Klipper
      restarts as `startup`; the service is built with `Machine(pause=time.sleep)` (the default does not wait, so start-up would give up at once).
- [ ] ICD-03 section 3 (c)'s table of a board that comes back (kept its power, had shut down, lost its power) is run in the CI job through the real Moonraker, and
      a Klipper upgrade that changes a message or an order turns it red. The probe to start from: commit `42088ba5`, `software/service/.probe/`.
      If that makes the task too big, split it off as a `fw` task on `release/firmware/test-install.sh`.
