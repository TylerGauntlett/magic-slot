---
id: T-0244
title: Read the five normally-closed switches without inversion in the firmware, its tests and the motion interface
lane: fw
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [simulation/klipper/, docs/interfaces/ICD-03-motion.md, release/firmware/, lanes/fw/, lanes/fw/findings/T-0244.md]
claimed_by: R-20261210-2002-worker-T-0244
---

## Goal

ICD-02 section 2 (T-0194, merged) wires the X, Y and Z home switches, the cup switch and the wall-end switch normally closed and names their pins `^PIN`. The firmware still says `^!`: with the switches as wired, the first real homing would stop at once and a broken wire would read "not pressed". Bring the firmware to the interface before ICD-02 and ICD-03 freeze.

## Context

- `lanes/elec/findings/T-0194.md` (Impacts on fw); `docs/interfaces/ICD-02-electrical.md` section 2; ADR-0019
- `simulation/klipper/config/machine.cfg` lines 41, 53, 66, 102 and 138 to 141 (`^!X_STOP`, `^!Y_STOP`, `^!Z_STOP`, `^!CUP_SWITCH`, `^!WALL_END`); the probe comment at line 92 states the polarity backwards; line 649's comment goes with the `!`
- `simulation/klipper/test_macros.py` line 1470 asserts `^!WALL_END`; `docs/interfaces/ICD-03-motion.md` line 174; `simulation/e2e/coverage.py` line 211 and the generated `COVERAGE.md`; check whether the replay's simulated pins (`sim-replay.cfg`, `mcu-linux`) and `check_pins.py` assume the old polarity
- `human/bench/B-002-pick-rig.md` line 389 has `rig.cfg` with `^!WALL_END`: propose the change to qa (T-0234 edits that page), do not edit it
- Since T-0195 a macro refusal that changes name or order turns `sim e2e` red: run the whole replay
- T-0201, T-0224 and T-0210 edit `machine.cfg` and ICD-03 too: keep to the pin lines and their comments

## Acceptance criteria

- [ ] The five pins read `^` with no `!` in `machine.cfg` and every file generated from it; the comments say which state is pressed and what a broken wire reads
- [ ] `check_pins.py` fails if a switch pin's polarity differs from ICD-02 section 2 (its self-test shows it catching one)
- [ ] `pytest simulation/klipper`, `pytest simulation/e2e` and `pytest simulation/twin` pass; the `sim e2e` and `sim-klipper` checks are green with every stream replayed and nothing allow-listed
- [ ] ICD-03 line 174 and `COVERAGE.md` agree; ICD-03's change log has a line
- [ ] `lights` has no `pwm: True` (a comment says why: the regulator is switched, not dimmed)
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- `hold_current` and the drive figures (T-0201)
- An assert that `wall_columns` reads 0 after `FIRMWARE_RESTART` (fw, proposed)

Created by R-20261210-1827-synth (2026-12-10).
