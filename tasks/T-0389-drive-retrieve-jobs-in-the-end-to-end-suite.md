---
id: T-0389
title: Bring lists of cards out through the service's planner in the end-to-end suite
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0360]
needs: none
outputs: [simulation/e2e/, lanes/sim/findings/T-0389.md]
claimed_by: R-20261224-0318-worker-T-0389
---

## Goal

The end-to-end suite retrieves cards the way the machine does. Since T-0360 `POST /jobs` `retrieve` plans with `software/service/retrieval.py`; the suite
still calls the reference `Machine.retrieve`, a card at a time, so the planner has never met faults at the threshold rates.

## Context

- `lanes/app/findings/T-0360.md` (Impacts: sim, Proposed next tasks); `software/service/jobs.py` `_retrieve`; `STATE_MACHINE.md` section 8
- `simulation/e2e/harness.py` `World.retrieve`, `test_e2e.py` `test_retrieve_a_decklist`, `report.py`, `predict.py`, `coverage.py` line 298

## Acceptance criteria

- [ ] A list of cards comes out through the job's own planner, at the fault rates the suite uses today and at 2, 3 and 4 columns; each run ends with exactly the
      wanted cards on the retrieved tray, scratch empty, and the catalog equal to the twin.
- [ ] A firmware shutdown and a power cut in a dig and in a delivery are among them; after each the same request brings the rest.
- [ ] The estimate's `seconds` and `moves` are compared with what the run took, with and without faults, and the finding says how far a fault rate moves them.
- [ ] `predict.py` and `report.py` follow the planner the job uses, or the finding says why they keep the reference; `COVERAGE.md` names the right function.
- [ ] `sim e2e` stays inside its time limit in CI.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Any change to the planner. A fault found in it becomes an `app` task.

Created by R-20261223-2303-reviewer (2026-12-23) from review of T-0360 (#481).

## Amendment (R-20261224-0227-reviewer, 2026-12-24)

- [ ] From T-0376 (#490): `simulation/e2e/coverage.py` still lists `/events` and `/jobs/estimate` as served by nobody; correct the row and regenerate its page.
