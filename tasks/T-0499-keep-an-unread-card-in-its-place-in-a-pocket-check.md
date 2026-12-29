---
id: T-0499
title: Keep an unread card in its place among a pocket check's readings, and let the floor's match take the job's new cards
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [software/service/pickplace.py, software/service/STATE_MACHINE.md, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0499.md]
claimed_by: R-20261229-1344-worker-T-0499
---

## Goal

T-0451's soak counts three rare gaps in how a checked pocket is matched to the catalog. Two have a proposed cure: a reading of `none` is not kept in its place, so the places below it are
wrong and a second corrected card can lose its own; and a card new in this job stays out of the match at the pocket's floor (also T-0280's and T-0446's proposal). After this task both are closed
or the finding says, with counts from the soak, why one stays.

## Context

- `lanes/app/findings/T-0451.md`: the three gaps, each counted by cause, and "Proposed next tasks"
- `software/service/pickplace.py`: `_rematch` and the check of a pocket; `software/service/STATE_MACHINE.md` section 9, the fifth table
- `docs/interfaces/ICD-05-catalog-schema.md` section 5: the `service_…` tables are outside the freeze. `service_reverify_read.scryfall_id` allowing NULL needs a line in the document's Status
  paragraph and a step in `Machine._migrate`, not an ADR (C-2343). **No frozen table, view or column changes**
- The job `soak (answers)` of the `service` workflow is the proof

## Acceptance criteria

- [ ] A reading of `none` keeps its place among a re-verify's readings; a catalog written before this change still opens (`_migrate`), by a test.
- [ ] The floor's match takes the job's new cards, or the finding shows with the soak's ledger why it must not.
- [ ] The soak's table of the three gaps is regenerated: the two counts are zero or explained. A test each for what changed.
- [ ] ICD-05 says what changed in the `service_…` table, with its change-log line; `test_icd05.py` passes.
- [ ] `service`, `sim e2e` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The third gap (a check that stopped and was never gone on with). The two cures T-0492 proposes for a touch noise above 0.030 mm: they wait for B-002.

Created by R-20261228-1511-synthesizer (2026-12-28) from the review note of T-0451 (#697).
