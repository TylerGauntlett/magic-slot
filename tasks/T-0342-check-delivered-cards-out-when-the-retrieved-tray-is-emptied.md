---
id: T-0342
title: Check delivered cards out of the catalog when the retrieved tray is emptied
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0324, T-0339]
needs: none
outputs: [software/service/, lanes/app/findings/T-0342.md]
claimed_by: R-20261223-0843-worker-T-0342
---

## Goal

T-0324's worker saw that after a retrieval and an emptied tray "Calibrate the camera" is still refused with `tray_not_empty`: the catalog keeps
the delivered cards on the tray. ICD-04 says an emptied tray (a touch that reads `floor`) makes every delivered card a `checkout` row.

## Context

- `lanes/app/findings/T-0324.md`, last proposed task (an observation; not re-run at review)
- ICD-04 2b, row `retrieved_tray_not_empty`; ICD-05 `checkout` and `placement`; `Machine.tray_closed` and `calibrate_camera` in `software/service/pickplace.py`
- T-0339 changes where a tray's floor comes from: build on its result

## Acceptance criteria

- [ ] The refusal is reproduced by a test that fails on `main` before the change: retrieve, empty the tray, close it, `calibrate_camera`.
- [ ] A closed retrieved tray that touches `floor` turns every delivered card into a `checkout` row in one transaction, and a power cut in the middle
      leaves either all or none of them.
- [ ] A tray put back untouched changes nothing; a partly emptied one asks `retrieved_tray_not_empty`, and both of its answers do what ICD-04 2b says.
- [ ] A checked-out card fed in again is matched to its checkout (ICD-05 3.5); `catalog.diff` is `{}` after each case.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The app's screens; decks.

Created by R-20261223-0219-reviewer (2026-12-23) from T-0324's review (#418).
