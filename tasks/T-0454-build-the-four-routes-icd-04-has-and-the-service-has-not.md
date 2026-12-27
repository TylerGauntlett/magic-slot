---
id: T-0454
title: Build the four routes ICD-04 has and the service has not, and test that every path has one
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [software/service/, software/app/openapi.yaml, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0454.md]
claimed_by: R-20261227-1807-worker-T-0454
---

## Goal

`openapi.yaml` lists 28 paths and methods; the service answers 24. Nothing says so when one is missing, and no open task held them until now. This is what is left before `app` can mark ICD-04 ready.

## Context

- `lanes/sys/findings/T-0220.md` (Evidence; Impacts: app); `docs/interfaces/README.md`, "Freeze plan" (row 7)
- ICD-04 and `software/app/openapi.yaml`: `GET /photos/{card_id}`, `POST /cards/{card_id}/write_off`, `GET` and `PUT /settings`; `software/service/api.py`
- T-0325 (vision) may add one `settings` key: keep the keys as ICD-04 and ICD-06 state them

## Acceptance criteria

- [ ] Each of the four answers as ICD-04 says, its errors included, with a service test that holds the answer to `openapi.yaml`; or ICD-04 and the file drop it for the MVP, with the reason as a judgment call.
- [ ] A write-off is journalled as ICD-05 has it and loses no other card; a setting survives a restart.
- [ ] A test fails when a path and method of `openapi.yaml` has no route, or a route is not in the file.
- [ ] `service` passes; the finding says whether ICD-04 can be marked ready now, and if not, which task it waits on.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Screens in the web app for these (propose them).

Created by R-20261225-1354-reviewer (2026-12-25) from review of T-0220 (#575).
