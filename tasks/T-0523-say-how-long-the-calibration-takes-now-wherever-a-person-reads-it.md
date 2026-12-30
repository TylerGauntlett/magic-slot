---
id: T-0523
title: Say how long the calibration takes now, wherever a person or the app reads it
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0516, T-0519]
needs: none
outputs: [software/app/web/app.js, docs/interfaces/ICD-04-service-api.md, release/guide/USER_MANUAL.md, lanes/app/findings/T-0523.md]
claimed_by: R-20261230-1440-worker-T-0523
---

## Goal

T-0516's safer search takes about 10, 16 and 22 minutes at two, three and four columns, where it took 9, 14 and 20. The app and the manual still promise "up to 20 minutes", which a four-column wall now passes.

## Context

- ICD-03 section 6 (b), "First calibration", for the figures; `lanes/sim/findings/T-0516.md`, Impacts on `app` and `docs`
- `software/app/web/app.js` `LOST_RUNS` and its browser test; ICD-04 section 2 (the row of `track_stalled` and the "9, 14 or 20 minutes" above it); `software/service/STATE_MACHINE.md` ("9, 14 or 20 minutes"); `release/guide/USER_MANUAL.md` ("gives up to 20 minutes for it")
- ICD-04 is frozen: a time in a sentence is no name, shape or code. Use a change-log line, and say so in the finding

## Acceptance criteria

- [ ] The app's sentence holds at four columns, and ICD-04, the state machine and the manual say the same.
- [ ] Any limit in the service that waits for a calibration (a timeout, a stale rule, an estimate) is checked against 22 minutes plus one stop and `HOME`, and the finding names each.
- [ ] `service`, `guide pages`, `demo` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Making the calibration faster.

Created by R-20261229-0811-reviewer (2026-12-29) from T-0516's finding (#735).
