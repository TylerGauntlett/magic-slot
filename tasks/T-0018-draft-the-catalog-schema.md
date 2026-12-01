---
id: T-0018
title: Draft the catalog schema
lane: app
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-05-catalog-schema.md]
claimed_by: R-20261201-2036-worker
---

## Goal

Define card instance, pocket, ordered position, move log, checkout, and Scryfall identifiers, as a draft ICD.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `lanes/app/LANE.md`, `lanes/app/INBOX.md`

## Acceptance criteria

- [ ] Schema supports replaying the move log to rebuild state
- [ ] Example queries for search and for Moxfield export
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
