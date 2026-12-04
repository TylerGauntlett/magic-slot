---
id: T-0037
title: Draft the bom lane architecture record
lane: bom
phase: F1
status: review
priority: 1
depends_on: [T-0022]
needs: none
outputs: [lanes/bom/RECORD.md]
claimed_by: R-20261204-1532-worker-bom
---

## Goal

Fill in `lanes/bom/RECORD.md` from this lane's F1 decisions so Tyler can approve the lane's headline design at G1.

## Context

- `meta/PROTOCOL.md` section "Two tiers of decision"
- `lanes/bom/LANE.md`, `lanes/bom/findings/`, this lane's ADRs in `docs/decisions/`

## Acceptance criteria

- [x] Every headline decision is stated in plain language a non-specialist can judge, with a sketch, diagram or table where it helps
- [x] Each links to the ADR or finding that supports it
- [x] Both boundary lists are filled in
- [x] Status set to Proposed and an approval request added to `human/INBOX.md` (status set; the INBOX line is superseded by ADR-0014, see the finding's judgment calls)
- [x] Every number that matters carries an evidence tag

## Out of scope

- Making new design decisions; if one is missing, propose the task that makes it.

## Since ADR-0014

The record is now the lane report: fill every section of `meta/templates/report.md` (summary, headline decisions, what is proven and how, judgment calls, what waits on the physical world). Make each headline decision on best judgement; Tyler reviews afterwards and nothing waits on his tick. Mark the report `Status: Proposed` when done.

## Added by R-20261204-1503-synth

T-0022 is merged: the register (`lanes/bom/build_bom.py` → `release/bom/bom.csv`), O-001, the US re-sourcing (C-02) and the open O-002 (T-0086) are the lane's headline material.

Priority raised to 1 by R-20261204-1503-synth: G1 waits only on the lane reports and O-002's parts list; nothing else in this lane is nearer the gate.
