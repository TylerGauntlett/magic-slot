---
id: T-0169
title: Drive the track by the rack and add MEASURE_WALL: rotation distance, limits for four columns, faults, ICD-03
lane: fw
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0071]
needs: none
outputs: [simulation/klipper/config/machine.cfg, simulation/klipper/, docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0169.md]
claimed_by:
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
