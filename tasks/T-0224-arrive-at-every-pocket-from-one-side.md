---
id: T-0224
title: Arrive at every pocket from one side, in the firmware and the twin together
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0223]
needs: none
outputs: [simulation/klipper/config/machine.cfg, simulation/klipper/, simulation/twin/, simulation/e2e/, docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0224.md]
claimed_by: R-20261211-0030-worker-T-0224
---

## Goal

The child task T-0169 split off (its acceptance criterion 2, partly met): `_GOTO` still arrives at a pocket from either side, which leaves 0.94 mm of placing against a ±0.75 mm budget on the rack's `[assumed]` backlash. Make every pocket arrival one-sided in the firmware and in the twin's paths and clock in one pull request.

## Context

- `sync/runs/R-20261209-2207-synth.md` (review of #252): criterion 2, defects 2, 4 and 7
- `lanes/fw/findings/T-0169.md` (Proposed next tasks, first item); ADR-0027 Amendment 1 (one-sided arrival is a requirement)
- `lanes/sim/findings/T-0177.md`: `RACK_BACKLASH_MM` 0.45 with counts at 0.20 and 0.70; "one-sided arrival in the twin" proposed there
- `simulation/twin/movetime.py` (`travel_path`), `simulation/e2e/TIMES.md`, `simulation/klipper/carry_clock.py`

## Acceptance criteria

- [ ] `_GOTO` overshoots and comes back when the target is approached from the far side (1 mm unless the finding shows another figure), under the held-card travel rule of T-0122; a macro test shows the final approach direction for a pocket reached from each side
- [ ] The twin's `travel_path` and its clock make the same move, backlash acts only on what one-sided arrival leaves, and `TIMES.md` is regenerated; say what it costs per 100 cards filed against Q-008's 30 minutes
- [ ] `_GOTO`'s id bound follows the measured wall: on a measured four-column wall the fourth column's ids are accepted (review defect 7: it used `c.cols`)
- [ ] `TRAY_RELEASE` checks `E_COVER_OPEN` first, as ICD-03 says (review defect 4), or ICD-03 is changed to the order the macro uses, with the reason
- [ ] `sim e2e` passes at 2, 3 and 4 columns with Klipper replaying every stream; ICD-03 carries the rule
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- `TRAY_RELEASE` and `TRAY_POP_MM` removal (proposed separately, fw + sim)
- `max_offset` against accumulated joints (T-0210, amended)
