---
id: T-0235
title: Forget the wall count on every route a firmware restart can take, and keep Stop now from being restarted by a recovery
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [software/service/, docs/interfaces/ICD-04-service-api.md, simulation/e2e/, lanes/app/findings/T-0235.md]
claimed_by: R-20261210-1649-worker-T-0235
---

## Goal

Review of T-0233 and T-0184 (both merged 2026-12-10) found three paths where the service gets a firmware restart or a stop wrong. T-0233 forgets the count only on an error classified `other` with `homed` false; T-0184 can now read the firmware's state, which is the better signal.

## Context

- `sync/runs/R-20261210-1539-synth.md` (the two reviews); `lanes/app/findings/T-0233.md`, `lanes/app/findings/T-0184.md`
- `software/service/pickplace.py`: `_recover`, `_recover_steps`, `_no_answer`, `fault_cleared`, `_ready`, `Machine.stop`; `software/service/STATE_MACHINE.md` sections 4, 7 and 11
- Gap 1 (T-0233): a restart seen as a dropped link. At four columns, `FAULT link_lost` then `fault_cleared` sends `GOTO_POCKET 31` three times with no `MEASURE_WALL` and ends `FAULT recovery_failed`, on every clear
- Gap 2 (T-0233): a restart while idle, no error reported. The next cycle sends `HOME` then `GOTO_POCKET 31`, is refused, and returns to `IDLE` with `wall_known` still true
- Gap 3 (T-0184): `restart` stays true until a shutdown is first seen, so Stop now pressed during a recovery begun by `fault_cleared` or a service start is restarted and homed with no person answering (log: STOP, release, RESTART, home; ends `LOOSE`, never `FAULT stopped`); `stopping` stays true afterwards, so a later real shutdown would be reported as `stopped`; a shutdown in mid-recovery is restarted once, against T-0184's own first judgment call
- ICD-03 section 1 "The measured wall" (T-0223): the firmware forgets its count on any restart and holds an unmeasured wall to the two-column starter

## Acceptance criteria

- [ ] A test at four columns for each of gaps 1 and 2 fails on today's `main` and passes: the service sends `MEASURE_WALL` before any pocket beyond the starter after any firmware restart, however it learned of it (prefer the firmware state T-0184 reads, or a refusal that names the unmeasured wall; say which and why)
- [ ] Stop now during any recovery ends in `FAULT` (`stopped`) with no restart and no `HOME` until a person answers; `stopping` is cleared when the fault is answered; a shutdown during a recovery ends in `FAULT` (`shutdown`); a test for each
- [ ] `STATE_MACHINE.md` and ICD-04 say what the code does; `pytest software` and `pytest simulation/e2e` pass; `python3 simulation/e2e/coverage.py --check` passes
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Carrying the firmware's `state_message` to the app (proposed)
- Writing a card off after a `wall_count` fault for a removed column (T-0226 or after it)
- The twin holding the starter (sim, proposed): keep `holds_the_starter` in the tests

Created by R-20261210-1539-synth (2026-12-10).
