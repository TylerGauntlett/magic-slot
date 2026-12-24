---
id: T-0376
title: Send the app what changes over `GET /events`, so that no page has to ask again and again
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0359]
needs: none
outputs: [software/service/, software/app/openapi.yaml, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0376.md]
claimed_by: R-20261224-0127-worker-T-0376
---

## Goal

An open page learns of a new state, a job's progress and an attention item opening or closing within about a second, from one stream. Until this is done
the app has to poll `/status` and `/attention`.

## Context

- ICD-04 section 2, the row `GET /events`, and the event shapes it names; `closed_at` in section 2b (`grep -n "events" docs/interfaces/ICD-04-service-api.md`)
- `lanes/app/findings/T-0359.md` (Proposed next tasks); `software/service/attention.py` `items` (read, not stored), `api.py` ("Threads", `OwnPages`), `serve.py`

## Acceptance criteria

- [ ] `GET /events` sends every event ICD-04 lists that the service can produce today, each fitting `openapi.yaml`; the ones it cannot are named in the ICD.
- [ ] An attention item that opens and closes gives one event each, with the item's id; a jam in an intake answered over HTTP is the test.
- [ ] The stream never waits on or slows the machine's thread, held by a test with a card in mid-move; several pages at once and a page that stops reading are tested.
- [ ] A page that connects late or again gets a consistent picture (how is stated in ICD-04); the stream ends cleanly when the service stops.
- [ ] Another page's request is refused as on the other routes. `service`, `sim e2e` and `sim pi parity` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The web app; the read-only catalog routes, `/pockets` included (T-0351).

Created by R-20261223-1412-reviewer (2026-12-23) from review of T-0359 (#452).
