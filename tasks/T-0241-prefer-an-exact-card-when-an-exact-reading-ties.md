---
id: T-0241
title: Prefer an already-exact card when an exact reading ties with a name-only card's wrong best guess
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [software/service/, docs/interfaces/ICD-05-catalog.md, lanes/app/findings/T-0241.md]
claimed_by: R-20261211-1126-worker-T-0241
---

## Goal

T-0193 (merged) matches an exact reading against a name-only card's candidates and settles that card as the exact printing. Review found a tie that settles the wrong card for good; close it so a settle is never silent and wrong.

## Context

- `lanes/app/findings/T-0193.md`; `sync/runs/R-20261210-1827-synth.md` (review of T-0193)
- `software/service/pickplace.py` `_match` orders by `score` then the rule's order; a name-only card's wrong best guess scores 0, the same as a truly exact card
- Reproduced by review: card 1 is truly `b`, filed `name_only` with best guess `b-promo`; card 2 is exact `b-promo`; both missing, card 1 older. Feeding the physical `b-promo` (read exact) matches card 1 and settles it as exact `b-promo`; feeding `b` then creates a third card and card 2 stays missing. The same happens when card 2 is an open checkout, because missing cards are searched first
- The soak cannot show it: its "-other" printing never exists physically
- `test_an_exact_reading_prefers_the_card_whose_best_guess_it_is` passes on the code before T-0193 too; there is no test that an exact reading outside the candidates is a different card; ICD-05 3.9 says the service adds "any missing column" where `_migrate` adds only `candidates`

## Acceptance criteria

- [ ] The reproduced case is a test that fails on today's `main` and passes: an exact reading goes to an already-exact card of that printing (missing or checked out) before any name-only card whose candidates hold it
- [ ] The soak gains a case where the wrong best guess is a printing that is also physically in the wall, and reports phantom missing, duplicates and open checkouts for it
- [ ] A test shows an exact reading outside a name-only card's candidates is a different card; the test named above is changed so it fails on the old code or is removed
- [ ] ICD-05 3.4 and 3.9 and `STATE_MACHINE.md` say what the code does; ICD-05's change log has a line
- [ ] `pytest software` and `pytest simulation/e2e` pass
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Merging a `none` re-read with its missing row when a person names it (app, proposed)
- Measuring best-guess accuracy (vision, proposed)

Created by R-20261210-1827-synth (2026-12-10).
