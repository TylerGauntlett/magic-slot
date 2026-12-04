---
id: T-0036
title: Draft the app lane architecture record
lane: app
phase: F1
status: claimed
priority: 2
depends_on: [T-0018, T-0019]
needs: none
outputs: [lanes/app/RECORD.md]
claimed_by: R-20261204-0743-worker-app
---

## Goal

Fill in `lanes/app/RECORD.md` from this lane's F1 decisions so Tyler can approve the lane's headline design at G1.

## Context

- `meta/PROTOCOL.md` section "Two tiers of decision"
- `lanes/app/LANE.md`, `lanes/app/findings/`, this lane's ADRs in `docs/decisions/`

## Acceptance criteria

- [ ] Every headline decision is stated in plain language a non-specialist can judge, with a sketch, diagram or table where it helps
- [ ] Each links to the ADR or finding that supports it
- [ ] Both boundary lists are filled in
- [ ] Status set to Proposed and an approval request added to `human/INBOX.md`
- [ ] Every number that matters carries an evidence tag

## Out of scope

- Making new design decisions; if one is missing, propose the task that makes it.

## Since ADR-0014

The record is now the lane report: fill every section of `meta/templates/report.md` (summary, headline decisions, what is proven and how, judgment calls, what waits on the physical world). Make each headline decision on best judgement; Tyler reviews afterwards and nothing waits on his tick. Mark the report `Status: Proposed` when done.
