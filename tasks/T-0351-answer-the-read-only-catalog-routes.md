---
id: T-0351
title: Answer ICD-04's read-only catalog routes, so the app shell has cards, decks, review and pockets to show
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0341]
needs: none
outputs: [software/service/, software/app/openapi.yaml, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0351.md]
claimed_by: R-20261223-1540-worker-T-0351
---

## Goal

A phone can ask the service what the machine holds: the routes that only read the catalog answer over HTTP as `/status` does.

## Context

- `lanes/app/findings/T-0341.md` (How it is built; Proposed next tasks); `software/service/api.py`, `catalog_file.reading`, `test_serve.py`
- ICD-04 sections 1, 2, 2.1; `software/app/openapi.yaml`; the ICD-05 views

## Acceptance criteria

- [ ] `GET /cards`, `/printings/{scryfall_id}/copies`, `/decks`, `/decks/{deck_id}`, `/review`, `/pockets` and `/calibration` answer from a connection of the
      request's own; none waits for the machine's thread, held by the test T-0341 wrote.
- [ ] Every answer, its errors included, validates against `openapi.yaml` with unlisted fields failing, on an empty catalog and on one with cards
      stored, checked out, missing and in review.
- [ ] A wrong or missing parameter gets the error ICD-04 names, never a 500; text from a person reaches SQL as a bound value only.
- [ ] The time `GET /cards` takes on a full catalog is measured in CI and tagged as that, not as a Pi's.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Any route that writes or moves; `/attention`, `/events`, `/photos`, `/export`, `/settings`; the web app.

Created by R-20261223-0609-reviewer (2026-12-23) from review of T-0341 (#429).
