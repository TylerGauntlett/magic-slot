---
id: T-0281
title: Close what review left in the count read before a move, in the calibrate job after a silent restart, and when a cover is opened with a card held
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [software/service/, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0281.md]
claimed_by: R-20261213-1614-worker-T-0281
---

## Goal

T-0242 (merged, #323) reads the firmware's column count before every `GOTO_POCKET` beyond the starter and has `check_columns` count first. Its review found one claim that is false on `main`, one branch no test holds, and one new behaviour that drops a card the machine is still holding.

## Context

- `lanes/app/findings/T-0242.md`, `software/service/pickplace.py` (`_to_pocket`, `_counted`, `CountLost`, `check_columns`, `calibrate_wall`, `_cycle`), `software/service/calibration.py:22-24`, `software/service/STATE_MACHINE.md` sections 4, 7 and 11, ICD-04's change-log line for T-0242, `simulation/twin/twin.py` (`open_cover`), `simulation/twin/TIMES.md`
- What review found:
  1. **`calibrate_wall` still tests `self.wall_known` only** (`pickplace.py:764` at review). At four columns: count, `firmware_restart` while idle, `calibrate_wall()` goes `WALL` → `motion_error` → `RECOVER` → `IDLE` with `wall_known` still true and the firmware's count 0, on every call. The finding ("both of which now count first"), `calibration.py`'s docstring and ICD-04's change-log line ("before every move to a pocket beyond the starter"; not true for `CAL_TOUCH`) say otherwise.
  2. **The up-front count in `check_columns`** (`pickplace.py:607-625` at review: `IDLE` → `WALL` → `IDLE` and three fault branches) can be removed with every test green, because `_probe` counts anyway. It matters when `check_columns` calibrates an uncalibrated column after an idle restart.
  3. **`count_lost` assumes a zero count with a card on the cup means the pump stopped and the card fell.** The twin's `open_cover` zeroes the count and leaves the pump on. Cover opened then closed while carrying to pocket 34: the service sends `RELEASE` and drops a card it still held (`LOOSE`); before T-0242 three refused moves ended in `FAULT` (`recovery_failed`) with the card held; with the destination in the starter both recover `card_still_held` and place the card. No test covers it.
  4. `_to_pocket` passes `getattr(self, "_job_id", None)`, which only `check_columns` and `calibrate_wall` set and nothing clears: a count inside a card cycle may log wall changes under an old job's id (from reading; not reproduced).
  5. A count inside `_to_pocket` does not re-check that the pocket's column still exists; `_wall_before_move` does.
  6. `STATE_MACHINE.md` section 11 says `MEASURE_WALL` takes about 12, 31 and 50 s; `simulation/twin/TIMES.md` says 18, 49 and 80 s.
- T-0280 also edits `pickplace.py`, `test_pickplace.py` and `STATE_MACHINE.md` (other functions): merge `main` first if it has merged.

## Acceptance criteria

- [ ] Point 1 is a test that fails on today's `main`; `calibrate_wall` counts when the firmware has no count (or you say why it should not), and the three statements are true.
- [ ] Point 2 has a test that fails when the up-front count is removed.
- [ ] Point 3: a test opens and closes a cover with a card held on the way to a pocket beyond the starter. The service does not release a card the vacuum switch says it still holds; choose what it does (count and carry on, as in the starter, is the cheapest to reverse), record it as a judgment call, and bring `CountLost`'s docstring and the `TO_DST`/`count_lost` row in line.
- [ ] Points 4 to 6 are closed or shown not to be defects, with the command and its output in the finding.
- [ ] `pytest software` and `pytest simulation/e2e` pass; `python3 simulation/e2e/coverage.py --check`; ICD-04 has a change-log line if it changed; every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Deleting `holds_the_starter` and `counted_before_beyond` from the tests (app, proposed)
- The tie and the soak (T-0280)

## Amendment (synthesizer R-20261213-0914-synth, 2026-12-13)

From T-0249 (merged, #325): `MEASURE_WALL` is stated as about 18 / 49 / 80 s in ICD-03 and `machine.cfg` (`simulation/twin/TIMES.md`).

- [ ] `software/service/STATE_MACHINE.md` (line 599) says 18, 49 and 80 s, not 12, 31 and 50; whatever timeout the service sets on the count allows 80 s plus a margin at four columns, and a test holds it.
