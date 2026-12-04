---
id: T-0023
title: Draft all ICDs from the lane decisions
lane: sys
phase: F1
status: review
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

- [x] Each ICD exists at Draft with owner and consumers
- [x] Conflicts listed with a proposed resolution or an ADR stub
- [x] Every number that matters carries an evidence tag
- [x] Finding written with Impacts and Proposed next tasks

## Out of scope

- Detailed design beyond what the goal names; propose it as next tasks instead.

## Added 2026-12-04 (R-20261204-0814-synth)

- ICD-03 (motion): `LIFT`, `GOTO_STATION`, tray release, and error strings that say whether the firmware shut down or only refused a command (finding T-0059; T-0072 implements them)
- ICD-06 (recognition): a result may be "name certain, printing one of these ids" (finding T-0058)
- Mechanical envelope: take it from ADR-0016 and finding T-0065; the depth (244 or 250 mm) is being settled by T-0067
- ICD-05 itself is amended by T-0075; do not edit it here
