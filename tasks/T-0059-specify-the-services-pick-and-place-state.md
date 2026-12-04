---
id: T-0059
title: Specify the service's pick-and-place state machine
lane: app
phase: F1
status: claimed
priority: 1
depends_on: [T-0041]
needs: none
outputs: [software/service/STATE_MACHINE.md, lanes/app/findings/T-0059.md]
claimed_by: R-20261204-0718-worker-app
---

## Goal

The service, not the firmware, sequences every pick (T-0015). Write the state machine for intake, transfer, retrieve and re-verify, including the suspect-pocket rules the twin found necessary (T-0041), jam handling, and recovery after power loss with a card on the cup. Check it against the reference controller in `simulation/twin/controller.py`.

## Context

- `lanes/fw/findings/T-0015.md`, `lanes/sim/findings/T-0041.md`, `lanes/sys/findings/T-0050.md`
- `docs/interfaces/ICD-05-catalog-schema.md` section 3.6 (pocket check log), `docs/decisions/ADR-0013-camera-and-pi-placement.md` (photo at intake)
- `lanes/app/LANE.md`, `lanes/app/INBOX.md`

## Acceptance criteria

- [ ] Every state and transition listed, with the signal that causes it (touch height, vacuum, camera, motion error)
- [ ] Suspect-pocket rules from T-0041 and the re-verify procedure are included; each traces to a twin test or a new one
- [ ] Recovery after power loss and after a jam is specified, including what the catalog logs and when
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0545-synth from the findings merged on 2026-12-04.
