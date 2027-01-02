---
id: T-0632
title: Give the twin's clock the waits Klipper makes between moves, and make TIMES.md again
lane: sim
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0622]
needs: none
outputs: [simulation/twin/movetime.py, simulation/twin/twin.py, simulation/twin/TIMES.md, lanes/qa/thresholds.md, lanes/sim/findings/T-0632.md]
claimed_by:
---

## Goal

The twin adds up the planned moves and leaves out what Klipper waits after each `M400` and each probe, about 3 s a card move. `TIMES.md` says 31 minutes for 100 cards onto both levels; on the real Klipper with the simulated board it is nearer 36, against Tyler's 30 (Q-008).
After this task the twin's card moves take what the firmware takes, and every figure derived from them is right again.

## Context

- `lanes/qa/findings/T-0622.md` (the waits, timed; two card moves, step by step, Klipper against twin); `lanes/qa/cycle_time.py` `WAITS`; `lanes/qa/cycle_time_live.py` (how they were timed)
- `simulation/twin/movetime.py`: `touch_s`, `lift_s`, `release_s`, `move_s`, and `restarted_s`, which `MEASURE_WALL` uses already; `twin.py` `_charge`; `times.py` prints `TIMES.md`
- `lanes/qa/thresholds.md` section 3 and rows TH-T1 to TH-T5; the files that quote `TIMES.md`: `grep -rln 'TIMES.md' --include=*.md --include=*.py .`

## Acceptance criteria

- [ ] TOUCH, GRIP, LIFT, RELEASE and the travel commands cost the twin what they cost Klipper: the two card moves of T-0622 agree within 0.5 s each (11.0 and 15.5 s before the vacuum's wait), by a test. The rule is the macros' stops, not one number added to a move. `cycle_time.py` takes its waits from there, or says why not; `MEASURE_WALL` is not counted twice.
- [ ] `TIMES.md` is printed again; `thresholds.md` section 3 and TH-T1 to TH-T5, the app's report and whatever else quotes a changed figure agree with it. No mark moves: Tyler's 30 minutes stay, and a mark that is now missed is said to be missed.
- [ ] Time limits in the service and the tests that rest on the twin's clock still have room, or are raised with the reason.
- [ ] No file in `release/guide/` is edited: that would hold the order point (T-0571). If a figure there follows from this clock, leave that one source as it is and propose the edit.
- [ ] `board`, `sim twin`, `sim e2e`, `service`, `demo`, `release checks` and what else starts are green. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Making the machine faster (T-0633).

Created by R-20270102-2048-reviewer (2027-01-02) from the review of T-0622 (#930). The order point does not wait for it.
