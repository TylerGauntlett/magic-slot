---
id: T-0075
title: Amend ICD-05 for the pick-and-place state machine
lane: app
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0075.md]
claimed_by: R-20261204-0831-worker-app
---

## Goal

`software/service/STATE_MACHINE.md` and ICD-05 disagree on five points. Amend the ICD so the catalog can record what the state machine does, and keep the twin and the model passing against it.

## Context

- `software/service/STATE_MACHINE.md` (sections 7 and 8), `lanes/app/findings/T-0059.md` (first proposed task)
- `docs/interfaces/ICD-05-catalog-schema.md` section 3.6
- `lanes/vision/findings/T-0058.md` (a result may be "name certain, printing among these")
- `lanes/app/LANE.md`, `lanes/app/INBOX.md`

## Acceptance criteria

- [ ] `service_pocket_height` and `service_inflight` are defined; the `cause` list is extended; the service may write a `correction`; a missing card is defined and intake reuses it; section 3.6's "a fault marks both pockets" is replaced by the touch table
- [ ] `python3 -m pytest software/service simulation/twin` passes, and the `service` and `sim-twin` jobs are green
- [ ] The change is listed in the finding for `human/REVIEW.md` (interface change)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0814-synth from the findings merged on 2026-12-04 (T-0058, T-0059, T-0064, T-0065, T-0032, T-0036).
