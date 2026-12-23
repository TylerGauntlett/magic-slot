---
id: T-0347
title: Check a power cut just after a card lands on a tray that was put back, and a first calibration with cards already stored
lane: app
phase: F1
status: review
priority: 2
model: opus
depends_on: [T-0339]
needs: none
outputs: [software/service/pickplace.py, software/service/test_pickplace.py, lanes/app/findings/T-0347.md]
claimed_by: R-20261223-0904-worker-T-0347
---

## Goal

Two paths that T-0339 read in the code and did not test end right, or are shown to be right already.

## Context

- `lanes/app/findings/T-0339.md`, "Proposed next tasks", second and third items. Both are readings of the code, not results.
- Recovery compares an empty-cup touch with 0.15 mm (`MISMATCH_MM`), so a tray that moved up to 0.55 mm (`SEAT_MM`) may end as `fault` with a missing
  card. `_settle_seat`'s source touch happens after the card is down and before the transaction, which makes that window longer.
- `_keep` deletes a tray's stored height when its floor changes; a storage pocket's floor may move too, and its height was measured from the old one.

## Acceptance criteria

- [ ] A test cuts the service at `released` and during the source touch, with the retrieved and the reject tray put back 0.3 and 0.45 mm off, both ways:
      after the restart the card is logged once, nothing is missing, and `catalog.diff` is `{}`. It is shown failing first, or the finding says it never did.
- [ ] The cover loop opened during that source touch ends the same way.
- [ ] A test calibrates a built wall for the first time with cards already touched in storage: the next correct job marks nothing `suspect`; the same proof rule.
- [ ] ICD-05 section 3.8 or 3.11 and `STATE_MACHINE.md` follow if a rule changes; the `service` and `sim e2e` workflows pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- How intake ends (T-0346, merged).

Created by R-20261223-0506-reviewer (2026-12-23) from review of T-0339 (#424).

## Amendment (R-20261223-0843-reviewer, 2026-12-23)

From T-0346 (merged, #434; `lanes/app/findings/T-0346.md`, "Proposed next tasks", second item; read from the code, not tested):

- [ ] A test cuts the service just after an unreadable card (no printing) from the feed tray was set down on the reject tray and before it is
      logged, also during the second look at the feed tray (`_nothing_picked`): after the restart the card is logged on the reject tray once, or
      the finding says why a person has to be asked. Recovery accepts "at its destination" only for a card with a printing today.
