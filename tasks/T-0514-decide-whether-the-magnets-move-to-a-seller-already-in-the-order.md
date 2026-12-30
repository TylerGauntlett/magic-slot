---
id: T-0514
title: Decide whether the cover magnets (S-041) move to a seller already in the order, now that a stronger grade passes the cover sums
lane: bom
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0505]
needs: none
outputs: [lanes/bom/findings/T-0514.md]
claimed_by: R-20261230-0641-worker-T-0514
---

## Goal

T-0459 showed an N52 magnet passes every cover-sensor, cover-hold and tray-hold row at both ends of its range, so S-041 may change seller and save about one parcel. Nobody holds the decision.
Make it: move or stay. Nothing is ordered either way; the register is a proposal until Tyler orders at the order point.

## Context

- `lanes/elec/findings/T-0459.md` (the table, the 0.35 N the tower lid is over its 15 N mark unscaled at N52's strongest, Proposed next tasks); `lanes/elec/scripts/magnet_grades.py`
- `release/bom/bom.csv` row S-041 and the candidate seller's row; T-0214's finding for the parcel saving ($1.49); `lanes/bom/build_bom.py`
- If it moves, five figures follow in ICD-02 section 6 (Frozen: values, one change-log line), ADR-0018 and the pull in ICD-01; `check_icd02.py` names each. T-0505 gives the three scripts one `GRADE`.

## Acceptance criteria

- [ ] The candidate's page is looked up (search first, fetch a returned URL): price, stock, pack size, grade, and which of 6 and 3 mm is the diameter. Each with `[verified: <url>, <date>]`. If the page cannot settle diameter against thickness, the answer is "stay" and the finding says so.
- [ ] The finding weighs the saving against the tower lid's margin and against changing five figures in a Frozen document, and decides. Cheapest to reverse wins when it is close.
- [ ] If it moves: the register, the order page (`build_bom.py`), `GRADE`, ICD-02 section 6, ADR-0018 and ICD-01's pull change in this one pull request, each ICD with a change-log line; `bom`, `cad`, `elec cables` and `release checks` pass. If it stays: `human/REVIEW.md` section 3's queued line is named in the finding as closed.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The price re-read of the other lines (T-0502). The spool count (T-0506).

Created by R-20261229-0122-synthesizer (2026-12-29) from the review of T-0459 (#704).
