---
id: T-0545
title: Stop the service when the stop comes while it is starting, and have the install test wait for the screen's unit
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0507]
needs: none
outputs: [software/service/serve.py, software/service/, release/software/test-install.sh, lanes/app/findings/T-0545.md]
claimed_by: R-20261230-0002-worker-T-0545
---

## Goal

`service install` was red twice on 2026-12-29 on two timing faults that no change under test had caused. One is a real fault on a Pi: a `systemctl stop card-catalog` within a second of the start was
lost, and the service served on until systemd killed it 30 s later. The other is the test's own: it reads the screen's unit once while that is still `activating`. After this task a stop always stops, and the check is red only for a fault.

## Context

- `lanes/sim/findings/T-0507.md`, Impacts (`app`): runs 52612159098 (the lost stop) and 52615642428 (the screen's unit)
- `software/service/serve.py` `main()`: its own SIGTERM handler raises `SystemExit` until uvicorn takes the signal over in `server.run`; where the signal went was not traced
- `release/software/test-install.sh`, part `restarted` (`systemctl is-active card-catalog-screen` is read once; `wait_for` is there); `.github/workflows/service-install.yml`

## Acceptance criteria

- [ ] The finding says how the stop was lost, shown by a test that fails on today's `serve.py`.
- [ ] A SIGTERM at any moment of the start (building the hardware, homing, just before and just after uvicorn takes over) ends the process within a few seconds; a test sends it at each of those moments, on the twin.
- [ ] `test-install.sh restarted` waits, with a limit, for the screen's unit to be `active`; a unit that never gets there still fails it.
- [ ] `service` and `service install` are green. Finding with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- What the machine does with a card in the air at a stop (settled in ICD-04 and the state machine). The units' own settings, unless the lost stop is theirs.

Created by R-20261229-2153-reviewer (2026-12-29) from review of T-0507 (#758).
