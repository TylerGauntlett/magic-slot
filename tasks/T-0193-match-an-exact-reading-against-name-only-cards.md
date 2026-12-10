---
id: T-0193
title: Match an exact reading against a catalogued name-only card's candidates, and soak with a wrong best guess
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [software/service/, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0193.md]
claimed_by: R-20261210-1725-worker-T-0193
---

## Goal

A card filed as "name sure, printing one of these" is recognised as the same card when a later reading is exact, instead of being marked missing while a second card is created.

## Context

- `lanes/app/findings/T-0085.md`; `software/service/pickplace.py` (`_options`, `_missing`, `_log`, `_log_found`): they compare only `card_identity.scryfall_id`, the best guess
- Found on review of T-0085 with a probe test: true printing b is filed name_only with best guess b-promo; a re-verify reads exact b; card 1 is marked `missing`, a new card 2 is created, and card 1 leaves the review queue silently. The pocket's contents end up right, a phantom missing card remains, and a checkout would stay open on return. The soak cannot show it because its stand-in's best guess is always right
- Smaller points from the same review: candidate matching takes the first row that matches any candidate, with no preference for the best guess; `CREATE TABLE IF NOT EXISTS service_inflight` adds no column to a database that already exists

## Acceptance criteria

- [ ] An exact reading that is among a catalogued name_only card's `ident_candidate` rows matches that card; the test from the review (above) is in `software/service` and passes; whether the exact reading then settles the printing and closes the review row is decided and recorded as a judgment call
- [ ] The soak has a variant where the best guess is wrong at a stated rate `[assumed]`, and reports missing and duplicate cards; `STATE_MACHINE.md` and the model agree
- [ ] `pytest software simulation/e2e` passes; if ICD-05 changes, the change is listed in the finding for `human/REVIEW.md`
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The review screen and its ICD-04 endpoint (proposed in app's inbox)

Created by R-20261206-0922-synth (2026-12-06).
