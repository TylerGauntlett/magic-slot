---
id: T-0031
title: Draft the mech lane architecture record
lane: mech
phase: F1
status: review
priority: 2
depends_on: [T-0010, T-0011, T-0053, T-0057]
needs: none
outputs: [lanes/mech/RECORD.md]
claimed_by: R-20261204-0815-worker-mech
---

## Goal

Fill in `lanes/mech/RECORD.md` from this lane's F1 decisions so Tyler can approve the lane's headline design at G1.

## Context

- `meta/PROTOCOL.md` section "Two tiers of decision"
- `lanes/mech/LANE.md`, `lanes/mech/findings/`, this lane's ADRs in `docs/decisions/`

## Acceptance criteria

- [x] Every headline decision is stated in plain language a non-specialist can judge, with a sketch, diagram or table where it helps
- [x] Each links to the ADR or finding that supports it
- [x] Both boundary lists are filled in
- [x] Status set to Proposed (the `human/INBOX.md` request is superseded by ADR-0014; see the finding)
- [x] Every number that matters carries an evidence tag

## Out of scope

- Making new design decisions; if one is missing, propose the task that makes it.

## Since ADR-0014

The record is now the lane report: fill every section of `meta/templates/report.md` (summary, headline decisions, what is proven and how, judgment calls, what waits on the physical world). Make each headline decision on best judgement; Tyler reviews afterwards and nothing waits on his tick. Mark the report `Status: Proposed` when done.
