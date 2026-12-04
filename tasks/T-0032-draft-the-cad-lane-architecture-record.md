---
id: T-0032
title: Draft the cad lane architecture record
lane: cad
phase: F1
status: claimed
priority: 2
depends_on: [T-0012, T-0013]
needs: none
outputs: [lanes/cad/RECORD.md]
claimed_by: R-20261204-0805-worker-cad
---

## Goal

Fill in `lanes/cad/RECORD.md` from this lane's F1 decisions so Tyler can approve the lane's headline design at G1.

## Context

- `meta/PROTOCOL.md` section "Two tiers of decision"
- `lanes/cad/LANE.md`, `lanes/cad/findings/`, this lane's ADRs in `docs/decisions/`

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
