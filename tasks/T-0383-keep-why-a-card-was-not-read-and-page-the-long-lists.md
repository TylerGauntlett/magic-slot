---
id: T-0383
title: Keep why a card was not read, and send search and review in pages a phone can take
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0351]
needs: none
outputs: [software/service/, software/app/openapi.yaml, docs/interfaces/ICD-04-service-api.md, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0383.md]
claimed_by: R-20261227-0941-worker-T-0383
---

## Goal

Review says why the machine was unsure, and no list the app asks for is half a megabyte.

## Context

- `lanes/app/findings/T-0351.md`: on a full catalog one letter in `GET /cards` answers with 453 kB and `GET /review` with 572 kB; recognition's own reason is thrown
  away when a card is filed (`pickplace.reading`), so `ReviewItem.reason` is made from the outcome
- `software/service/catalog_read.py`, `test_catalog_read.py`; ICD-04 sections 2 and 2.1; ICD-05 3.4; ICD-06 (what a reading carries); `software/app/wireframes.html`

## Acceptance criteria

- [ ] The reading's reason is kept with its `ident_log` row, a catalog made before this opens without it, and `ReviewItem.reason` words it for a person.
- [ ] `GET /cards` and `GET /review` have a limit and a way to ask for the rest that misses and repeats nothing when a card is filed in between; a test holds it.
- [ ] The answer says how many rows there are in all; the size of one page on a full catalog is measured in CI.
- [ ] The cards that are out with no deck can be opened from the Decks screen as a deck's can; ICD-04 and `openapi.yaml` say how.
- [ ] Every answer validates against `openapi.yaml`; `service` and `sim pi parity` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Photos (ICD-04 2f); the app shell.

Created by R-20261223-1609-reviewer (2026-12-23) from review of T-0351 (#465).
