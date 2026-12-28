---
id: T-0425
title: Check a card nobody asked for out to no deck when a person takes it off the retrieved tray
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0402]
needs: none
outputs: [software/service/jobs.py, software/service/retrieval.py, software/service/test_retrieve_job.py, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0425.md]
claimed_by: R-20261228-0436-worker-T-0425
---

## Goal

A double can leave a card on the retrieved tray that no list wanted. If the person empties the tray before the next retrieval takes it back, the catalog files it under the deck of the job that brought
it, which never asked for it. After this task it is out with no deck.

## Context

- `lanes/app/findings/T-0402.md`, "Proposed next tasks"; `software/service/retrieval.py` `_unasked`, `brought_by`; `software/service/jobs.py` `deck_of`
- ICD-05 3.5 (which deck a `checkout` row gets), `STATE_MACHINE.md` section 8

## Acceptance criteria

- [ ] An extra card taken off the retrieved tray gets a `checkout` row with no deck; the wanted cards of the same job keep theirs. An extra card that a later list wanted goes to that list's deck.
- [ ] It is decided, and recorded as a call, whether the person is told that such a card was among those taken.
- [ ] Tests over HTTP: the tray emptied after a job that ended before it took the double back, and `GET /decks` then counts only what was asked for.
- [ ] ICD-05 3.5 says it; `service`, `sim e2e` and `sim pi parity` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Which cards count as extra (T-0402).

Created by R-20261224-1342-reviewer (2026-12-24) from review of T-0402 (#519).
