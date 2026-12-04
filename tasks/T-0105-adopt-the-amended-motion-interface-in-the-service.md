---
id: T-0105
title: Adopt the amended motion interface in the service's motion adapter
lane: app
phase: F1
status: todo
priority: 1
depends_on: [T-0104]
needs: none
outputs: [software/service/, lanes/app/findings/T-0105.md]
claimed_by:
---

## Goal

The service matches motion errors by names that ICD-03 no longer has, assumes positive heights, and does not know the machine parks and releases its motors after ten idle minutes. Bring the adapter and the state machine in line.

## Context

- `docs/interfaces/ICD-03-motion.md` section 3 (a refusal, a Klipper message, a shutdown)
- `lanes/fw/findings/T-0072.md` (Impacts: app)
- `software/service/STATE_MACHINE.md`
- `lanes/app/LANE.md`, `lanes/app/INBOX.md`

## Acceptance criteria

- [ ] The adapter finds the `E_` name inside the message text; `E_NO_TOUCH` and `E_HOME_FAILED` are gone from the service
- [ ] Heights from `TOUCH` are handled with zero at the top; the height table and the double-pick repair still pass their tests
- [ ] A job that starts after an idle park sends `HOME` first, with a test
- [ ] The model check against ICD-05 still passes
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1828-synth from the findings merged on 2026-12-04.
