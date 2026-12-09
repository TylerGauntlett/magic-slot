---
id: T-0210
title: Revise ICD-03's wall calibration for the walls the head can reach, and test the idle timeout's offset
lane: fw
phase: F1
status: todo
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-03-motion.md, simulation/klipper/config/machine.cfg, simulation/klipper/test_macros.py, lanes/fw/calibration_sim.py, lanes/fw/findings/T-0210.md, lanes/fw/home_overtravel.py, lanes/fw/findings/T-0129.md]
claimed_by:
---

## Goal

T-0128 added `CAL_TOUCH` and `SET_LEVEL_OFFSET` and found that ICD-03 section 6 (b)'s method, centring a pocket between opposite walls, cannot run: the head cannot reach the far wall in Y for any pocket (10 − 39.9 < 0, 107 + 39.9 > 120) nor in X for the last column (649 + 27.2 > 652). `calibration_sim.py`'s accuracy figures assume four walls. Rewrite the method for the walls that can be touched and restate the accuracy.

## Context

- `lanes/fw/findings/T-0128.md` (Impacts → fw, app) and the review of #223 in `sync/runs/R-20261209-0523-synth.md`
- ICD-03 sections 1, 6 (b), 6 (c); `simulation/twin/test_icd.py` reads ICD-03: change document and twin together, or extend `AWAITING_TWIN` with the reason (T-0131 adds the commands to the twin)
- T-0169 (fw, ready) also edits `machine.cfg` and ICD-03: build on whichever merges first

## Acceptance criteria

- [ ] Section 6 (b) describes a sequence using only reachable walls, per column position (first, middle, last), with the peel posts fitted; `calibration_sim.py` is re-run for it and the X, Y and Z accuracy restated with tags.
- [ ] A check in `test_macros.py` fails when the idle timeout parks without the level offset (today only the word-for-word match with `_SIM_IDLE` guards it).
- [ ] The ICD-03 rows say what `SET_LEVEL_OFFSET` does to a head waiting low (`at` 0: the next `GOTO_POCKET` refuses `E_HEAD_DOWN` until `LIFT`) and which commands may follow `CAL_TOUCH` (`GOTO_STATION` and `TRAY_RELEASE` also work).
- [ ] `pytest simulation/klipper`, `pytest simulation/twin`, `sim-klipper` and `sim e2e` in CI are green.
- [ ] Evidence tags. Finding with Impacts (app: the calibration job's order of touches; vision: the station's hover height moves with level 1's offset), Proposed next tasks and Judgment calls.

## Out of scope

- The twin's commands (T-0131). The rack drive and cover stop (T-0169).

## Amendment (R-20261209-1415-synth, 2026-12-09)

- **From the review of T-0129 (merged): ICD-03 says the lift's first homing approach may be "at or under 19 mm/s" (lines 149, 178, 313).** The budget's exact ceiling is 18.66 mm/s; at 19 the margin is 0.096 mm, under the 0.1 mm it asks for. Re-run `python3 lanes/fw/home_overtravel.py`, write **18** in the three places (and in `lanes/fw/findings/T-0129.md` lines 26, 78, 93 with a dated note; `home_overtravel.py:129` rounds with `:.0f`: print it rounded down). Line 178 names "B-002 step 29"; the proposed step is 29b: use the name qa gives it (T-0161). `lanes/fw/home_overtravel.py` and `lanes/fw/findings/T-0129.md` are added to this task's outputs.
