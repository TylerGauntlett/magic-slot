---
id: T-0440
title: More of real life in the playground: a power cut, adding a column, and the fault rates as a switch
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0479]
needs: none
outputs: [demo/play/vm.py, demo/play/play.js, demo/tests/test_play_vm.py, lanes/demo/findings/T-0440.md]
claimed_by: R-20261228-0457-worker-T-0440
---

## Goal

Three things a person at the machine can meet and the playground cannot show yet (ADR-0030, "Not decided here").

## Context

- `Twin.power_loss`, `Twin.add_column` / `remove_column`, `params.ASSUMED_RATES` and `lanes/qa/thresholds.md`; the app's `add_column` and `empty_column` jobs (ICD-04 2.1)
- `demo/grow.json` and the walk-through's first act already draw a column going on; `demo/play/vm.py` `boot()` already keeps the twin when it is called a second time

## Acceptance criteria

- [ ] "Pull the plug": the twin loses power, the service starts again on the same folder and twin, and the app shows what the service makes of it (a test files cards across a cut and ends with the catalog matching the twin).
- [ ] Adding a column through the app's own job, with the person's steps as hands' acts; the picture shows the wall as the twin has it. If the picture cannot draw a fourth column, the finding says so and the task ends at what it can draw.
- [ ] A switch for the twin's fault rates: none (as now), and the rates the repository states, each named with its evidence tag on the page. No rate is invented here.
- [ ] `demo/build.py --check` and `pytest demo/tests` pass in the `demo` workflow, the playground's two test files included.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Rates measured on the bench (B-002 is not run).

Created by R-20261224-1913-human-assist (2026-12-24) on Tyler's word in chat ("create these"), after ADR-0030 (#539).

## Amendment (R-20261227-0347-reviewer, 2026-12-27)

The built app has no button that starts `add_column` or `empty_column` (`lanes/docs/findings/T-0363.md`). T-0479 (app) adds both, so this task waits on it.

## Amendment (R-20261228-0136-reviewer, 2026-12-28)

T-0439 has merged (#673): the playground keeps its machine in the browser. `VM._lay` refuses a kept machine of another width than the twin is made with, so adding a column has to make the twin with the kept `columns`;
otherwise the first reload after adding one ends at "Start over".

- [ ] After a column was added, a reload comes back on the wider wall (a test).
