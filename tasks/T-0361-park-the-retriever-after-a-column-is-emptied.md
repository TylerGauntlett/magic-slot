---
id: T-0361
title: End "Empty a column" with the retriever parked and holding, and ask the person to take the column off
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0359]
needs: none
outputs: [software/service/, software/app/openapi.yaml, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0361.md]
claimed_by: R-20261223-2302-worker-T-0361
---

## Goal

After `empty_column` says "can come off", nothing of the machine reaches into that column. Today the head stops at the last pocket it filed to, and the
cart can still reach into the column beside it; the user manual has the person press "Add a column" to park it.

## Context

- `lanes/docs/findings/T-0172.md` (Evidence, Impacts: app); `release/guide/USER_MANUAL.md` steps 14.1, 14.2 and 15.5
- `software/service/jobs.py` `_empty_column` (no park) and `_add_column` (parks, waits for the cover loop to open and close, then counts)
- ICD-04 sections 2.1 (`empty_column`) and 2b (`column_missing`); ICD-03 section 4 (motors let go after 600 s); ADR-0027 section 6 and Amendment 1

## Acceptance criteria

- [ ] `empty_column` parks and holds before it says the column can come off, then waits for the wall to change as `add_column` does; a cancel leaves the
      wall as it was. ICD-04 says so.
- [ ] A test on the twin empties the last column, takes it off without a second job, and ends with the right count and no card missing, at three columns and at four.
- [ ] The person's one answer that the column is gone is enough, or the finding says why two stay (from four columns the manual found two).
- [ ] The words of `column_missing` and its choices are in ICD-04, so the manual's `OPEN` in step 15.5 can close.
- [ ] Every answer validates against `openapi.yaml`; `service`, `sim e2e` and `sim pi parity` pass.
- [ ] Finding written with evidence tags, Impacts (docs: which steps change), Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The manual's text (T-0363). What the firmware does at 600 s with a cover open (fw's inbox).

Created by R-20261223-1042-reviewer (2026-12-23) from review of T-0172 (#446).
