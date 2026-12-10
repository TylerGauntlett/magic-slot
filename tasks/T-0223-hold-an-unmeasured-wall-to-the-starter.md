---
id: T-0223
title: Hold an unmeasured wall to the starter, and stop a dead wall-end switch from driving the cart into the cap
lane: fw
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [simulation/klipper/config/machine.cfg, simulation/klipper/test_macros.py, simulation/klipper/, docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0223.md]
claimed_by: R-20261210-0623-worker-T-0223
---

## Goal

T-0169 (#252, merged) drives the track by the rack and counts the wall with `MEASURE_WALL`. Review found two ways the cart can still be driven into the end cap. Close both, so the firmware is safe on a wall of any width before and during the count.

## Context

- `sync/runs/R-20261209-2207-synth.md` (review of #252): defects 1 and 3
- `lanes/fw/findings/T-0169.md` (Impacts on app and elec; judgment call "Before any `MEASURE_WALL`")
- `docs/interfaces/ICD-03-motion.md` sections 1 to 5 as T-0169 left them; `docs/decisions/ADR-0027-wall-grows-by-columns.md` Amendment 1 (strikers at 438 / 654 / 870)
- T-0170 (#253, app): the service now sends `MEASURE_WALL` after the start-up `HOME` and after a cover closes, so every end-to-end stream starts with it
- `lanes/sim/findings/T-0177.md`: the suite runs at two, three and four columns; ids are by column

## Acceptance criteria

- [ ] Before a `MEASURE_WALL` has succeeded since the last `HOME`, `_GOTO`, `CAL_TOUCH` and every other X move refuse a target beyond the two-column starter's travel (not `_CC.cols`); `test_the_measured_wall_limits_every_move` shows a two-column wall can no longer reach the cap, and the end-to-end streams at 2, 3 and 4 columns still replay in Klipper
- [ ] A wall-end switch that never trips (broken wire reads open on `^!PA1`) ends `MEASURE_WALL` after the first window past the last possible striker with `E_WALL_COUNT`, and never runs at travel speed against the cap; a test injects the dead switch. State the largest distance and speed at which the cart can meet the cap in that case
- [ ] If elec has not yet rewired the switch normally closed (T-0194, amended), say in the finding what changes in `machine.cfg` when it does (`^PA1`), and leave the pin file to `check_pins.py`'s rule: an ICD-02 row first
- [ ] ICD-03 states both rules; `simulation/twin/test_icd.py` and `python3 simulation/e2e/coverage.py --check` pass
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- One-sided arrival at a pocket, the fourth column's id bound and `TRAY_RELEASE`'s refusal order (T-0224)
- The twin's clock for `MEASURE_WALL` and its cover loop (T-0229)
