---
id: T-0085
title: File a card whose name is sure and printing is not, and queue it for review
lane: app
phase: F1
status: todo
priority: 2
depends_on: [T-0073]
needs: none
outputs: [software/service/pickplace.py, software/service/STATE_MACHINE.md, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0085.md]
claimed_by:
---

## Goal

Today the state machine sends every non-confident card to the reject tray, which on real images would reject about a third of a stack. ICD-06 now has three outcomes (`exact`, `name_only`, `none`). Make `name_only` cards go into storage, recorded with their candidate printings, and listed for the user to pick the printing later.

## Context

- `docs/interfaces/README.md` conflict 7; `docs/interfaces/ICD-06-vision.md` sections 2 and 3
- `lanes/app/findings/T-0075.md` (first proposed task; ICD-05 section 5 lists it as open)
- `lanes/vision/findings/T-0073.md` (the result shape, once merged)
- `lanes/qa/thresholds.md` TH-R1, TH-R2
- `lanes/app/LANE.md`, `lanes/app/INBOX.md`

## Acceptance criteria

- [ ] `ident_log` (or a table beside it) can record "name certain, printing one of these ids"; ICD-05 amended and `test_icd05.py` still passes
- [ ] The state machine files a `name_only` card and never rejects it; `none` still goes to the reject tray; the document and the executable model agree (the existing check passes)
- [ ] The soak table is re-run and the review-queue size per 100 cards is reported
- [ ] The interface change is listed in the finding for `human/REVIEW.md`
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1503-synth from the findings merged on 2026-12-04 (T-0020, T-0022, T-0023, T-0031, T-0033, T-0075).

## Added by R-20261204-1757-synth

- `Result.candidates` is a list of printing ids with the best guess first, holding only printings not ruled out (`lanes/vision/findings/T-0073.md`); ICD-06 describes objects. Build on the code and name the difference for T-0097.
- Plan for volume: 51.5 % of cards came back `name_only` in CI on scans; 232 of 605 lists have two entries.

## Amended by R-20261204-1828-synth (2026-12-04)

From T-0035: about 52 cards in 100 will be queued (51.5 % `name_only`); size the queue and the test for that. ICD-06 `candidates` are bare ids best-first in the code.
