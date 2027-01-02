---
id: T-0596
title: Write the pick rig's rig.cfg and its cycle script, and run both in the workflow bench pages
lane: fw
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0546]
needs: none
outputs: [simulation/klipper/config/, human/bench/B-002-pick-rig.md, software/service/moonraker_live/pick_rig.py, lanes/fw/findings/T-0596.md]
claimed_by: R-20270102-0304-worker-T-0596
---

## Goal

B-002 loads `rig.cfg` at setup L and runs a cycle script at steps 12, 14 to 16, 28, 32 and 54. Neither exists, so the rig cannot be started as the page says. After this task both are in the repository, the page names
them, and CI runs them on the simulated board.

## Context

- `human/bench/B-002-pick-rig.md`: `grep -n 'rig.cfg\|cycle script'`, setups L, N, O, P, steps 12 to 16, 28, 32, 54
- `lanes/sim/findings/T-0546.md`: the table of what is not run, and Impacts for `fw` (`[force_move]`, the empty `press_gcode:`, the lift's `[tmc2209 stepper_z]`); `lanes/fw/INBOX.md`, "from T-0239"
- `simulation/klipper/config/machine.cfg`, `mcu-skr-mini-e3-v3.cfg`; `software/service/moonraker_live/pick_rig.py` (`MACHINE`, `SKIPPED`)

## Acceptance criteria

- [ ] `rig.cfg` has the machine's lift, probe, outputs and macros with no X or Y, built from the machine's own files rather than copied where Klipper allows it, and everything the page has a person change in it. Klipper starts with it.
- [ ] The cycle script picks, lifts, places and swaps pockets as step 12 says, logs what steps 14 to 16, 28, 32 and 54 read out of its log, and stops safely on a failed pick, an error of Klipper's and Ctrl-C.
- [ ] `bench pages` runs the page's steps on `rig.cfg` in place of `machine.cfg`, and a short run of the cycle script on the simulated board, held to what the board did; `SKIPPED` loses what now runs. The job stays inside its time limit.
- [ ] B-002 says where both files are and how each is started; no pass mark changes. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Suction, friction and what a real card does. B-006 step 4.4's 1,000-pass script (propose it if it falls out of this one).

If it is too much for one session: `rig.cfg` first, the cycle script as a child task.

Created by R-20261231-1907-reviewer (2026-12-31) from the review of T-0546 (#839).
