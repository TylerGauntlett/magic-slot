---
id: T-0546
title: Run the pick rig's scripts and commands from B-002 against real Klipper and Moonraker on the simulated board
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0507, T-0525, T-0527]
needs: none
outputs: [software/service/moonraker_live/, .github/workflows/, human/bench/B-002-pick-rig.md, lanes/sim/findings/T-0546.md]
claimed_by: R-20261231-1621-worker-T-0546
---

## Goal

B-002's scripts and the lines it sends to Moonraker have run only against stand-ins, and T-0507 found that Klipper answers a mistyped command with `ok` and does nothing. On the rig that would read as a pick that failed.
After this task CI takes them from the page and runs what the simulated board can run, as it now does for B-007.

## Context

- `software/service/moonraker_live/first_build.py` and `lanes/sim/findings/T-0507.md`: how lines are taken from a page, held to what the machine did and to Klipper's log, and how a planted typo turns the job red
- `human/bench/B-002-pick-rig.md`: `grep -n '\.py\|curl\|gc "' ` for the scripts and commands; `fw` still owes the rig's own `rig.cfg`
- `service moonraker` takes about 33 of its 45 minutes: a second job or a workflow of its own is likely needed (then `meta/PROTOCOL.md`'s table names it)

## Acceptance criteria

- [ ] The finding lists every script and command line of B-002: run in CI, or not and why (a sensor or the rig's configuration that the simulated board does not have).
- [ ] What can run is taken out of the page itself and held to what the board did and to Klipper's log, not to the answer `ok` alone.
- [ ] A planted typo in one of them turns the check red. The job stays inside its time limit, and starts when B-002 changes.
- [ ] What was wrong on the page is corrected there; no pass mark changes. Finding with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Suction, friction and everything else only the rig shows. Writing `rig.cfg` (propose it to `fw` if it stops too much).

Created by R-20261229-2153-reviewer (2026-12-29) from review of T-0507 (#758).

Note from R-20261230-1001-reviewer (2026-12-30, review of T-0515, #788): B-006 step 4.12 has one console line of five commands that has never run on the simulated board: `HOME`, `MEASURE_WALL`,
`FORCE_MOVE STEPPER=stepper_x DISTANCE=2000 VELOCITY=40 ACCEL=1000`, `HOME`, `MEASURE_WALL`. Run it here too, taken from the page: the second `HOME` reports the slip as the page says, and the second `MEASURE_WALL` counts the same wall. If it does not fit this session, propose it as a task of its own.
