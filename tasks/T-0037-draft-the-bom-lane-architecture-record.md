---
id: T-0037
title: Draft the bom lane architecture record
lane: bom
phase: F1
status: todo
priority: 2
depends_on: [T-0022]
needs: none
outputs: [lanes/bom/RECORD.md]
claimed_by:
---

## Goal

Fill in `lanes/bom/RECORD.md` from this lane's F1 decisions so Tyler can approve the lane's headline design at G1.

## Context

- `meta/PROTOCOL.md` section "Two tiers of decision"
- `lanes/bom/LANE.md`, `lanes/bom/findings/`, this lane's ADRs in `docs/decisions/`

## Acceptance criteria

- [ ] Every headline decision is stated in plain language a non-specialist can judge, with a sketch, diagram or table where it helps
- [ ] Each links to the ADR or finding that supports it
- [ ] Both boundary lists are filled in
- [ ] Status set to Proposed and an approval request added to `human/INBOX.md`
- [ ] Every number that matters carries an evidence tag

## Out of scope

- Making new design decisions; if one is missing, propose the task that makes it.
