---
id: T-0341
title: Give the service a program that starts it and an HTTP server with its first routes, status and the guide pages
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0324]
needs: none
outputs: [software/service/, docs/interfaces/ICD-04-service-api.md, docs/interfaces/ICD-06-vision.md, lanes/app/findings/T-0341.md]
claimed_by: R-20261223-0506-worker-T-0341
---

## Goal

`software/service/` holds functions and a state machine, and nothing starts them on a Pi. When this is done one command starts the service,
which answers `GET /status` and `GET /guide/{path}` over HTTP. The other routes follow in tasks this one's finding lists.

## Context

- `lanes/app/findings/T-0324.md` (Result, Proposed next tasks); `software/service/STATE_MACHINE.md` sections 13 and 14
- ICD-04 section 2 (the two endpoints), 2a `Status`; `software/app/openapi.yaml`; ICD-06 section 5, "Folders on the Pi"
- `lanes/app/RECORD.md`, "Web framework and service framework": FastAPI is named and not verified as a choice. ADR-0008 (what CI shows of a Pi)

## Acceptance criteria

- [ ] One documented command starts, in order, the catalog database, `CardData`, `Station`, `Machine` and `Guide`, and then listens. It runs in CI
      against the twin and the simulated camera; the real motion client and camera are named as what a Pi still needs.
- [ ] The server library is chosen by lookup (version, licence, date) and pinned; nothing is downloaded at start.
- [ ] `GET /status` returns every required field of ICD-04 2a and validates against `openapi.yaml`, with card data, without it, and with an
      index that fails a check.
- [ ] `GET /guide/{path}` returns a page, a picture in a subfolder, `not_found` and `guide_not_installed`; a percent-encoded `../` never leaves the folder.
- [ ] A request during a card cycle neither blocks the cycle nor reads the database on the wrong thread; a test holds it.
- [ ] ICD-06 section 5's sentences on the missing program and server are brought up to date; every number that matters carries an evidence tag.
- [ ] Finding written with Impacts, Proposed next tasks (the remaining routes, grouped to fit one session each; the service's install script) and
      Judgment calls.

## Out of scope

- `POST` routes, the web app, the systemd unit and the install script, "Check for an update" (ICD-06 section 5, fifth duty: propose it after this).

Created by R-20261223-0219-reviewer (2026-12-23) from T-0324's review (#418).
