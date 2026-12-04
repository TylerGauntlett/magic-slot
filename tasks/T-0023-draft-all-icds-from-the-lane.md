---
id: T-0023
title: Draft all ICDs from the lane decisions
lane: sys
phase: F1
status: claimed
priority: 2
depends_on: [T-0010, T-0011, T-0014, T-0015, T-0016, T-0018, T-0050]
needs: none
outputs: [docs/interfaces/README.md]
claimed_by: R-20261204-0818-worker-sys
---

## Goal

Create draft ICD-01 to ICD-06 from the F1 ADRs and list every unresolved cross-lane conflict.

## Context

- `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`
- `docs/decisions/ADR-0012-f1-reconciliation.md` (from T-0050)
- `lanes/sys/LANE.md`, `lanes/sys/INBOX.md`

## Acceptance criteria

- [ ] Each ICD exists at Draft with owner and consumers
- [ ] Conflicts listed with a proposed resolution or an ADR stub
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.
