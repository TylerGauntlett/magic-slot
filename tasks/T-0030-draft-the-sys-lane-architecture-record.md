---
id: T-0030
title: Draft the sys lane architecture record
lane: sys
phase: F1
status: claimed
priority: 1
depends_on: [T-0023]
needs: none
outputs: [lanes/sys/RECORD.md]
claimed_by: R-20261204-1512-worker-sys
---

## Goal

Fill in `lanes/sys/RECORD.md` from this lane's F1 decisions so Tyler can approve the lane's headline design at G1.

## Context

- `meta/PROTOCOL.md` section "Two tiers of decision"
- `lanes/sys/LANE.md`, `lanes/sys/findings/`, this lane's ADRs in `docs/decisions/`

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

T-0023 is merged: the six ICDs and the 14-conflict list in `docs/interfaces/README.md` are the lane's main output; the report's headline decisions should include which document wins a disagreement and what is frozen at G2.

Priority raised to 1 by R-20261204-1503-synth: G1 waits only on the lane reports and O-002's parts list; nothing else in this lane is nearer the gate.
