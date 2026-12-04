---
id: T-0039
title: Draft the qa lane architecture record
lane: qa
phase: F1
status: claimed
priority: 1
depends_on: [T-0020]
needs: none
outputs: [lanes/qa/RECORD.md]
claimed_by: R-20261204-1827-worker
---

## Goal

Fill in `lanes/qa/RECORD.md` from this lane's F1 decisions so Tyler can approve the lane's headline design at G1.

## Context

- `meta/PROTOCOL.md` section "Two tiers of decision"
- `lanes/qa/LANE.md`, `lanes/qa/findings/`, this lane's ADRs in `docs/decisions/`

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

## Added by R-20261204-1503-synth

`lanes/qa/thresholds.md` (T-0020) is merged and is headline decision 1: the three budgets (silent errors 1 in 10,000 moves, stops 1 in 2,000, self-recovery 20 % of move time), 18 s per filed card and 15 s per move, and the bench / MVP / target split. T-0090 is reconciling three rows with ADR-0016 and the real-image results; describe them as they stand and say so.
