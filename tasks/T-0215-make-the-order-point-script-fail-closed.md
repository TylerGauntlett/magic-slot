---
id: T-0215
title: Make the order-point script fail closed, and prove its dispatch path on main
lane: qa
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [meta/order_point.py, lanes/qa/release_checks.py, .github/workflows/order-point.yml, lanes/qa/RECORD.md, lanes/qa/findings/T-0215.md]
claimed_by: R-20261209-1623-worker-T-0215
---

## Goal

`meta/order_point.py` (T-0138) prints OP-1 to OP-14. Tyler places his one order when it says the point is reached, so a line that reads `met` when it is not could spend money early; a wrong `not met` costs nothing. Review of #237 found five ways a line can read `met` wrongly. Close them so every line fails closed, and run the workflow's kept `workflow_dispatch` path, which has never run. Until this merges the synthesizer does not declare the order point from the script.

## Context

- `sync/runs/R-20261209-1540-synth.md` (review of #237: defects D1 to D9)
- `lanes/qa/findings/T-0138.md`, `docs/decisions/ADR-0023-one-order-at-the-order-point.md` (decisions 3 and 5)
- `meta/order_point.py`, `lanes/qa/release_checks.py`, `.github/workflows/order-point.yml`

## Acceptance criteria

- [ ] OP-6 (`order_point.py:199`): the phrase test never matches because `collide.py`'s docstring wraps; renaming the envelope import with green runs gave `met` while bought parts are not obstacles. Judge it from a field the sweep writes (`collide.json`; T-0135 is changing the sweep: build on what has merged, or propose the field to `demo`/`sim`), and read `not met` when the field is absent
- [ ] OP-5 (`:190`): a missing or renamed `stated_twice` key reads `not met`, not `met`
- [ ] OP-3 and OP-4 (`:165`, `:178`): an empty or missing manifest reads `by hand` or `not met`, never `met` ("0 of 0")
- [ ] OP-13 (`:270-273`): a bench file whose status is anything other than an exact known value (`requested`, `passed`, `failed`, `measured`) reads `not met`; "results in", bold text or a status below line 6 no longer reads `met`
- [ ] OP-8 (`release_checks.py`): emptying `UNPRICED` and rebuilding no longer reads `met` by itself: ADR-0023's manifest-to-row and row-to-instance checks are run, or the line names what it does not check and stays `by hand`
- [ ] OP-7 (`:225`) counts a task ID that is not on the board as not done; OP-2 refuses a commit that is not on `main` unless a flag says otherwise; `collect` (`:82-84`) cannot pick up an older run of the same SHA
- [ ] `python3 meta/order_point.py --test` has one failing-closed case per line above (the mutation that used to flip it), and runs in the `board` check
- [ ] `release_checks.py` scans `.xml`, `.gcode`, `.svg`, `.js` and extensionless files under `release/` and sees five-digit IDs, or the finding names each as a known gap
- [ ] The `order point` workflow is dispatched on `main` (`gh api -X POST repos/TylerGauntlett/magic-slot/actions/workflows/order-point.yml/dispatches -f ref=main`) and its run id, summary and whether the `op/` branch was deleted are in the finding; if a session cannot dispatch, say so and name the route
- [ ] `lanes/qa/RECORD.md:175` ("eleven not met") agrees with what the plain command prints
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Declaring the order point (the synthesizer, from a run link, ADR-0023 decision 5)
- Anything another lane owns: propose it in the finding.

Created by R-20261209-1540-synth from the review of T-0138 (#237).
