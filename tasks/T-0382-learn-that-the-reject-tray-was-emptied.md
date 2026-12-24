---
id: T-0382
title: Learn that the reject tray was emptied, and know a card from it when it is fed in again
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0351]
needs: none
outputs: [software/service/, docs/interfaces/ICD-04-service-api.md, docs/interfaces/ICD-05-catalog-schema.md, software/service/STATE_MACHINE.md, lanes/app/findings/T-0382.md]
claimed_by: R-20261224-0348-worker-T-0382
---

## Goal

A person who takes the cards off the reject tray and feeds them in again gets each counted once, and intake never stops for a tray that is empty.

## Context

- `lanes/app/findings/T-0351.md`, "Found, not fixed": no code takes a card off the reject tray in the catalog, so it stays in `placement` and the review queue, a card
  fed in again becomes a second card (`Machine._known` looks only at missing and checked-out cards), and after 100 of them intake gets `reject_tray_full`
- How the retrieved tray learns it was emptied: `lanes/app/findings/T-0342.md`; T-0377 (a tray pulled out under a held card) edits the same code

## Acceptance criteria

- [ ] A test on `main` first shows the fault as the finding describes it (read from the code so far, not played): the second card, and `reject_tray_full` on an empty tray.
- [ ] After the reject tray was opened and closed the service knows what is still on it, by looking, touching or asking; the finding says which and why, and what
      happens when only some of the cards were taken.
- [ ] A card fed in again takes up its old row when its reading allows it. When it was never read, the finding says what the catalog does so that it is not counted twice.
- [ ] The review queue, `/status` counts and `GET /review`'s reason for an `exact` card agree with the new rule; ICD-04 2.1 no longer says the card stays listed.
- [ ] A restart between the opening and the answer loses nothing; `service` and `sim e2e` pass, and the catalog agrees with the twin after each test.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The review screen; photos (ICD-04 2f).

Created by R-20261223-1609-reviewer (2026-12-23) from review of T-0351 (#465).
