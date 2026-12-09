---
id: T-0169
title: Drive the track by the rack and add MEASURE_WALL: rotation distance, limits for four columns, faults, ICD-03
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0071]
needs: none
outputs: [simulation/klipper/config/machine.cfg, simulation/klipper/, docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0169.md]
claimed_by: R-20261209-2123-worker-T-0169
---

## Goal

ADR-0027 replaces the track belt with a rack and a riding pinion and has the machine count its columns by driving to a striker on the end cap. Put that in the firmware config and the motion interface.

## Context

- `docs/decisions/ADR-0027-*.md` sections 1 and 6; `lanes/elec/findings/T-0071.md` (the wall-end switch's pin); `lanes/sim/findings/T-0163.md` if merged (the twin's `measure_wall`)
- `simulation/twin/test_icd.py` reads ICD-03: a change to ICD-03 turns `sim twin` red until the twin follows (T-0137's first PR failed this way): change both in one PR or keep the sentences the twin reads
- T-0122 and T-0129 edit the same files; build on what has merged

## Acceptance criteria

- [ ] X `rotation_distance` 62.61 `[derived]` with the working shown; position limits for 2, 3 and 4 columns chosen from the measured width
- [ ] `MEASURE_WALL` macro: drives to the striker, reports travel, faults with a named error if the travel fits no whole column count; arrival always from one side
- [ ] ICD-03 documents the command, its error and the one-sided arrival; the macro checks under real Klipper pass (22 on `main`), with new checks for the above; `sim twin` green
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The reach's `rotation_distance` 32 for the NEMA 11 (proposed, after T-0168)

## Amendment (R-20261206-0334-synth, 2026-12-06)

- **T-0071 and T-0166 have merged.** Wall-end switch on `^!PA1` (endstop-style; Z-probe header pins 3 and 5), cover loop on `^PA0` as a `gcode_button` (no move while high); aliases `COVER=PA0`, `WALL_END=PA1`; reach `run_current` 0.5 A (ICD-02, ADR-0005 Amendment 1).
- The track motor is a 17HS15-1504S1 (1.5 A rated), not S-026: choose its run and hold current (it parks 3 mm under a printed bin floor; T-0179 states the heat side). Backlash is drawn at 0.45 mm (0.20 to 0.70): one-sided arrival is a requirement. `MEASURE_WALL` must stop within about 1 mm of the trip: the motor is 2 mm from the cap wall after 1 mm of over-travel (T-0180 states the figure).
- **Add to the criteria (review of T-0154):** the firmware's pocket lookup (`machine.cfg` line 128 `variable_cols: 9`, lines 224 to 233) computes a pocket from its id by level; ADR-0027 numbers by column and the column count is known only at run time. T-0177 (sim) moves the numbering across twin, service and config in one pull request: if it has merged, build on it; if not, leave the lookup and say so.
- The twin already has `measure_wall` (T-0163), in `COMMANDS` and `PROPOSED_COMMANDS`; its count faults are `ValueError`s from `P.columns_from_travel`. Name the error(s) in ICD-03, the twin and `software/service/test_icd03.py` in one pull request or `sim twin` goes red.

## Amendment (R-20261209-0410-synth, 2026-12-09)

- **T-0099 and T-0122 have merged.** The pin file defines the aliases `COVER` and `WALL_END` (and `gpio18`, `gpio19` in the Linux process): use them as defined; a new pin needs an ICD-02 row first or `check_pins.py` fails. The travel rule is in `_GOTO` and `PARK`; `test_macros.py` crashes on any pump-on track move forward of the rule line, so the rack drive's moves are held to it too.
- **The cover loop is yours now** (T-0122 could not add it: the alias was not merged): `[gcode_button cover_loop]` on `COVER`; no move starts while it is open, a running move finishes and then holds; an ICD-03 row and a `test_macros.py` case.
- The reach's `rotation_distance` 32, the lift current and the checker's gaps are T-0201, after this task.
