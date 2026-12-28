---
id: T-0451
title: Correct some cards in the state machine's soak, with a camera that repeats its mistakes
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0446]
needs: none
outputs: [software/service/test_pickplace.py, software/service/soak_report.py, software/service/STATE_MACHINE.md, lanes/app/findings/T-0451.md]
claimed_by: R-20261228-1213-worker-T-0451
---

## Goal

A test in CI shows over many random runs that a person's corrections hold and that the rules T-0446 added lose no card. T-0446's own random runs (a card `missing` in 59 of 112 before, 15 after) came from a script that was not kept.

## Context

- `lanes/app/findings/T-0446.md` (Evidence, "Cases that stay ambiguous", Proposed next tasks); ICD-05 3.4
- `software/service/test_pickplace.py`: `soak` and the tests that call it; `soak_report.py` (the tables of `STATE_MACHINE.md` section 9); `test_corrections.py`, from "a corrected card read again" on
- `Machine._rematch` in `software/service/pickplace.py` may now write `remove` rows with reason `rematch`: the soak's ledger must leave removed cards out
- T-0306 edits `_rematch` and the soak too: do not run the two together

## Acceptance criteria

- [ ] The soak can have a person correct a share of the misread cards while the camera repeats its reading of the same card; without corrections its tables are unchanged.
- [ ] A test of a few seeds, short enough for the workflow `service`, holds: no correction is undone on a card that kept its place, and no card is lost or counted twice outside the cases ICD-05 3.4 calls ambiguous, each counted by its cause.
- [ ] `STATE_MACHINE.md` section 9 has the table with `[simulated]` figures; a wrong result found on the way is fixed if small, else proposed as a task.
- [ ] `service` and `sim e2e` pass; finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- How often a real camera repeats a mistake (vision). T-0280's proposal to let the job's new cards always join the floor's match.

Created by R-20261225-0842-reviewer (2026-12-25) from review of T-0446 (#562).

## Amendment (R-20261226-0659-reviewer, 2026-12-26)

T-0306 is merged (#602), so this task is free to run. "Tables unchanged" is now against T-0306's table in section 9. The physical soak is the job `soak` of
`service` (`soak_report.py physical --seeds 40 --strict`, about 6 min): it must stay green, and the new test may be a job beside it.
