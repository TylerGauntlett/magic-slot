---
id: T-0352
title: Run jobs over HTTP: start, watch, cancel and Stop now, for intake, calibration and the wall
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0341]
needs: none
outputs: [software/service/, software/app/openapi.yaml, docs/interfaces/ICD-04-service-api.md, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0352.md]
claimed_by: R-20261223-0746-worker-T-0352
---

## Goal

A person can start the machine's work from the app. Today the service answers questions and nothing over HTTP can make it move.

## Context

- `lanes/app/findings/T-0341.md`; `MachineThread.call` in `software/service/serve.py`; `software/service/api.py` (`status`: `job` and `last_job` are null)
- ICD-04 sections 1, 2.1, 2a, 2d; `STATE_MACHINE.md` for what a cancel and Stop now do; ICD-05 holds no table of ended jobs yet

## Acceptance criteria

- [ ] `POST /jobs` starts `intake`, `calibrate`, `add_column`, `check_columns` and `empty_column` on the machine's thread; one job at a time, a second gets
      ICD-04's error. `GET /jobs`, `/jobs/{job_id}` and `POST /jobs/{job_id}/cancel` answer as ICD-04 says.
- [ ] `POST /stop` cuts into a cycle in flight without waiting for the machine's thread; a test stops one with a card held.
- [ ] `/status` shows the running and the last ended job; ended jobs survive a restart, and one cut by a power cut is shown as what it was.
- [ ] **Another web page cannot start a job.** The API has no password and listens on the home network, so a body must be `application/json` or it is
      refused, and a request whose `Host` or `Origin` is not the machine's own is refused too (a JSON body alone does not stop DNS rebinding). The
      finding says which names count as its own and how an address typed as a number is handled; a test holds both.
- [ ] Every answer validates against `openapi.yaml`; the `service`, `sim e2e` and `sim pi parity` workflows pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- `retrieve`, `/jobs/estimate` and decklists; answers to attention items; `/events`. If this is too big for one session, split off the wall's jobs.

Created by R-20261223-0609-reviewer (2026-12-23) from review of T-0341 (#429).
