---
id: T-0052
title: Verify the control board's electrical limits
lane: elec
phase: F1
status: todo
priority: 2
depends_on: [T-0050]
needs: none
outputs: [lanes/elec/findings/T-0052.md]
claimed_by:
---

## Goal

ADR-0005 allocates pump, valve and lights to SKR Mini E3 V3.0 outputs whose current limits nobody has read. Verify them from the maker's own documents so ICD-02 can be drafted on facts.

## Context

- `docs/decisions/ADR-0005-controller-and-power.md` (section "Not verified")
- `docs/decisions/ADR-0011-f1-reconciliation.md` (light voltage, sensor wiring)
- `lanes/elec/LANE.md`, `lanes/elec/INBOX.md`

## Acceptance criteria

- [ ] Per-output current limit, driver current limit, 5 V rail capacity and mounting-hole pattern each verified from a maker document, or stated as not published with the fallback (measure on the bench)
- [ ] Power budget re-run with the pump, valve and lights named in ADR-0002 and ADR-0006 in place of the allowances
- [ ] States whether the ADR-0005 channel allocation stands; if not, proposes the change
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- The ICD-02 pin map itself (T-0023)
