---
id: T-0360
title: Bring cards out over HTTP: the retrieve job, its estimate and the decklist reader
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0352, T-0359]
needs: none
outputs: [software/service/, software/app/openapi.yaml, docs/interfaces/ICD-04-service-api.md, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0360.md]
claimed_by: R-20261223-2145-worker-T-0360
---

## Goal

A person asks for cards, or pastes a decklist, sees how long it will take, and gets them on the retrieved tray. `POST /jobs` answers `retrieve` with `invalid` today.

## Context

- ICD-04 sections 2.1, 2d and 2e; `software/service/jobs.py` (a job is a generator); `Machine.retrieve`; `lanes/app/findings/T-0341.md` and `T-0352.md`
- `software/planner_sim/` and finding T-0019 for the moves and the time; `simulation/e2e/test_e2e.py` `test_retrieve_a_decklist`

## Acceptance criteria

- [ ] `POST /jobs/estimate` answers ICD-04's `Estimate` and moves nothing; the time's source is named and tagged.
- [ ] The decklist reader does every case of section 2e, with a test for each, including lines it cannot read.
- [ ] `POST /jobs` with `retrieve` delivers the cards; `results`, `unavailable` and `retrieved_tray_full` are as section 2d says; a cancel finishes or undoes a dig.
- [ ] The finding decides whether a retrieval goes on after a restart, and ICD-04 2d says it; a test holds it, with a power cut in a dig.
- [ ] Every answer validates against `openapi.yaml`; `service`, `sim e2e` and `sim pi parity` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Checking delivered cards out when the tray is emptied (T-0342). If this is too big for one session, split off the decklist reader.

Created by R-20261223-0843-reviewer (2026-12-23) from review of T-0352 (#439).

## Amendment (R-20261223-0937-reviewer, 2026-12-23)

From T-0342 (#442; `lanes/app/findings/T-0342.md`), which checks delivered cards out when the tray is found empty:

- [ ] A retrieval's deck is kept with its job, and `Machine.deck_of` reads it, so each `checkout` row names its deck (until then every one is without, and
      `move_log` cannot be corrected later). A test empties the tray after a restart too.
- [ ] `Stop("tray_unsettled")` pauses a retrieval until the tray's item closes, as `STATE_MACHINE.md` section 8's table says, and does not count as a stalled try.

## Amendment (R-20261223-1609-reviewer, 2026-12-23)

From T-0351 (#465; `lanes/app/findings/T-0351.md`):

- [ ] A wanted name is matched on `printing.name` or `oracle_id` as ICD-05 3.1 now says they are written (`oracle_id` is `name:<name>`), compared with the search's
      own folding (`catalog_read.plain`), so a decklist's `Lim-Dul's Vault` finds `Lim-Dûl's Vault`.
