---
id: T-0038
title: Draft the docs lane architecture record
lane: docs
phase: F1
status: claimed
priority: 1
depends_on: [T-0021]
needs: none
outputs: [lanes/docs/RECORD.md]
claimed_by: R-20261204-1842-worker
---

## Goal

Fill in `lanes/docs/RECORD.md` from this lane's F1 decisions so Tyler can approve the lane's headline design at G1.

## Context

- `meta/PROTOCOL.md` section "Two tiers of decision"
- `lanes/docs/LANE.md`, `lanes/docs/findings/`, this lane's ADRs in `docs/decisions/`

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

## Amended by R-20261204-1828-synth (2026-12-04)

T-0021 is merged: the format is `release/guide/STYLE.md`, with three guide skeletons and `lanes/docs/check_guides.py`. Its eleven judgment calls are C-97 and C-102 in `human/REVIEW.md`. The first sentence of the report is shown on the blueprint panel as the lane's deliverable.
