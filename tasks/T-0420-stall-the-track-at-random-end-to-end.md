---
id: T-0420
title: Stall the track at random in the end-to-end suite and say how often a job should send HOME
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0390]
needs: none
outputs: [simulation/e2e/, lanes/sim/findings/T-0420.md]
claimed_by: R-20261227-2154-worker-T-0420
---

## Goal

A stalled track motor is found only by the next `HOME`, and in a long job none may come. Until then cards go down 1.25 mm or more beside their pockets `[derived]`. The suite shows what that
costs, and the app lane gets a number: how many cards between two `HOME`s.

## Context

- `lanes/app/findings/T-0390.md` ("What it does not catch", Impacts: sim, Proposed next tasks); `software/service/STATE_MACHINE.md` section 15
- `simulation/twin/twin.py` `stall_track`, `track_slips`; `simulation/e2e/test_paths.py` and `coverage.py`; `simulation/klipper/test_macros.py`

## Acceptance criteria

- [ ] A scenario stalls the track at a random move of a job, at two, three and four columns; the wall is calibrated again, the job ends and the catalog matches the twin. Real Klipper replays the stream.
- [ ] The finding counts, over enough seeds, the cards set down between the stall and the `HOME` that finds it: placed inside the lead-in, jammed, lost.
- [ ] The same count with a `HOME` at the start of each job and after every N cards, with the time it adds to Q-008's 30 minutes, and one recommended N for `app`.
- [ ] `coverage.py` has a row for the read of `track_slips`; `test_paths.py`'s docstring and `test_macros.py`'s model quote Klipper's names (`stepper_x`, `stepper_z`); `COVERAGE.md` is generated again.
- [ ] `sim e2e`, `sim-klipper` and `sim pi parity` pass; no jam or friction figure is presented as measured.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Building the extra `HOME` into the service (app, once N is known). How a real motor stalls (B-002).

Created by R-20261224-1112-reviewer (2026-12-24) from review of T-0390 (#515).
