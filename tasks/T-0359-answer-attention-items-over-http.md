---
id: T-0359
title: Show and answer attention items over HTTP, so a job that waits for a person can go on
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0352]
needs: none
outputs: [software/service/, software/app/openapi.yaml, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0359.md]
claimed_by: R-20261223-1141-worker-T-0359
---

## Goal

A jam, a loose card, a cover or a fault can be answered from the app. Today such a job can only be cancelled, stopped or restarted.

## Context

- ICD-04 section 2b (items, choices, answers) and the rows `GET /attention`, `POST /attention/{id}`, `POST /pockets/{id}/suspect` of section 2
- `lanes/app/findings/T-0352.md` (Impacts: app); `software/service/jobs.py`, `serve.py` `MachineThread.call`; `pickplace.py` `jam_cleared`,
  `loose_resolved`, `fault_cleared`, `cover_answered`, `column_answer`; `STATE_MACHINE.md` sections 5, 7 and 12

## Acceptance criteria

- [ ] `GET /attention` lists the open items with ICD-04's fields for each kind the service can be in; ids stay the same while an item is open.
- [ ] `POST /attention/{id}` takes each kind's choices and refuses the rest as ICD-04 says; a test runs a jam, a loose card, a cover and a fault in an
      intake: the job goes on after the answer and the catalog matches the twin.
- [ ] `POST /pockets/{id}/suspect` works as ICD-04 says. `pocket_is_right` works; `reverify` starts its job, or is split off as a task.
- [ ] Stop now pressed after an answer was sent but before it ran wins: the machine ends in `fault` (`stopped`), and a test holds it.
- [ ] The column check that the service starts by itself is a job with an id in `/status` (ICD-04 says `job` is null today), or the finding says why not.
- [ ] Every answer validates against `openapi.yaml`; another page's requests are refused here too; `service`, `sim e2e` and `sim pi parity` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- `/events`, `retrieve` (T-0360).

Created by R-20261223-0843-reviewer (2026-12-23) from review of T-0352 (#439).

## Amendment (R-20261223-0937-reviewer, 2026-12-23)

- [ ] From T-0342 (#442), which built the retrieved tray's question in `pickplace.py`: `retrieved_tray_not_empty` is listed and answered here too (`Machine.tray_item`,
      `tray_answered`; ICD-04 2b). A test answers `took_all` with cards still there, then with none, and `put_back`.
