---
id: T-0201
title: Set the reach's rotation distance and the lift's current as one number, and tie each pin name to its function
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0169]
needs: none
outputs: [simulation/klipper/, docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0201.md]
claimed_by: R-20261210-2115-worker-T-0201
---

## Goal

Three small things the reviews of T-0099, T-0122 and T-0168 left in the firmware configuration, done in one PR after T-0169 (same files) so the next reader finds one set of drive figures and a pin check that catches a swapped socket.

## Context

- `lanes/fw/findings/T-0099.md`, `lanes/fw/findings/T-0122.md`, `lanes/cad/findings/T-0168.md`
- `sync/runs/R-20261209-0410-synth.md` (the review results this task comes from)
- `simulation/klipper/config/mcu-skr-mini-e3-v3.cfg`, `simulation/klipper/check_pins.py`, `simulation/klipper/carry_clock.py`, `machine.cfg`
- `docs/interfaces/ICD-02-electrical.md` section 2 and 8 (elec states the lift current as one number in T-0179; build on it if merged), `docs/interfaces/ICD-03-motion.md` sections 1 and 4
- Klipper's own formula for the driver current: `klippy/extras/tmc2130.py` at the pinned tag (read it through CI, as T-0175 does; do not recall it)
- `lanes/fw/LANE.md`, `lanes/fw/INBOX.md`
- **Amended 2026-12-10 (R-20261210-1539-synth, from T-0179, merged):** elec states the currents in ICD-02 section 2: track run 0.8 A and **hold 0.4 A** (line 38; the pin file has no `hold_current`, and this reverses T-0169's "no hold"), lift 0.306 A as Klipper sets it (the pin file's comment says 0.337). `lanes/elec/findings/T-0179.md`, `lanes/elec/track_current.py`

## Acceptance criteria

- [ ] `[stepper_y] rotation_distance` is 32 (16-tooth GT2 pulley on the NEMA 11, drawn by T-0168), in `machine.cfg` and wherever the twin or the page read it; the end-to-end replay and `carry_clock.py` stay green
- [ ] The lift's `run_current` is one number everywhere (pin file, ICD-03 or its pointer to ICD-02, the fw report): the value whose real driver setting is 0.337 A unless elec's T-0179 has stated another; the comment at `mcu-skr-mini-e3-v3.cfg:31` says what Klipper really sets (`run_current: 0.31` gives 0.306 A, not 0.337), computed from Klipper's formula with the source tagged
- [ ] `check_pins.py` ties each alias name to its ICD-02 function row (swapping `PUMP` and `LIGHTS`, or `COVER` and `WALL_END`, fails) and checks pins used directly in a section of the pin file; a self-test case for each
- [ ] ICD-03 section 1's `GOTO_POCKET` and `GOTO_STATION` rows point at the travel rule in section 4, section 4 says `HOME` keeps the rule by homing the reach before the track, the change log's "three checks" names them, and the stale "332 tests" line is corrected or removed
- [ ] `carry_clock.py` reads the column count and pocket pitch from `machine.cfg` instead of copying them
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls
- [ ] (added 2026-12-10) `[tmc2209 stepper_x]` has `hold_current: 0.4` as ICD-02 section 2 states, or the finding says why not and tells elec; the lift's comment in the pin file gives the current Klipper really sets

## Out of scope

- Whether the lift reaches its top speed at that current: a torque question for bench test B-002 stage 2 (qa, T-0161 adds the step)
- The cover loop and `MEASURE_WALL` (T-0169)
- ICD-02's text (elec, T-0179)

Created by R-20261209-0410-synth (2026-12-09).
