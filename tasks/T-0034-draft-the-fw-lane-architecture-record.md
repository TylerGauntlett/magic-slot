---
id: T-0034
title: Draft the fw lane architecture record
lane: fw
phase: F1
status: claimed
priority: 1
depends_on: [T-0015]
needs: none
outputs: [lanes/fw/RECORD.md]
claimed_by: R-20261204-1519-worker-fw
---

## Goal

Fill in `lanes/fw/RECORD.md` from this lane's F1 decisions so Tyler can approve the lane's headline design at G1.

## Context

- `meta/PROTOCOL.md` section "Two tiers of decision"
- `lanes/fw/LANE.md`, `lanes/fw/findings/`, this lane's ADRs in `docs/decisions/`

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

ICD-03 (`docs/interfaces/ICD-03-motion.md`) now states the command set as drafted by `sys`; the report should say `fw` owns it and what is still open (safe homing, T-0072). A previous worker claimed this task and went stale without writing anything (PR #57, closed).

Priority raised to 1 by R-20261204-1503-synth: G1 waits only on the lane reports and O-002's parts list; nothing else in this lane is nearer the gate.
