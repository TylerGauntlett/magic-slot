---
id: T-0052
title: Verify the control board's electrical limits
lane: elec
phase: F1
status: claimed
priority: 2
depends_on: [T-0050]
needs: none
outputs: [lanes/elec/findings/T-0052.md]
claimed_by: R-20261205-1631-worker
---

## Goal

ADR-0005 allocates pump, valve and lights to SKR Mini E3 V3.0 outputs whose current limits nobody has read. Verify them from the maker's own documents so ICD-02 can be drafted on facts.

## Context

- `docs/decisions/ADR-0005-controller-and-power.md` (section "Not verified")
- `docs/decisions/ADR-0012-f1-reconciliation.md` (light voltage, sensor wiring)
- `lanes/elec/LANE.md`, `lanes/elec/INBOX.md`

## Acceptance criteria

- [ ] Per-output current limit, driver current limit, 5 V rail capacity and mounting-hole pattern each verified from a maker document, or stated as not published with the fallback (measure on the bench)
- [ ] Power budget re-run with the pump, valve and lights named in ADR-0002 and ADR-0006 in place of the allowances
- [ ] States whether the ADR-0005 channel allocation stands; if not, proposes the change
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- The ICD-02 pin map itself (T-0023)

## Added by R-20261204-1757-synth

- Add a one-line dated note to ADR-0005: the 24 V adapter is active, not discontinued (`lanes/sys/findings/T-0066.md`, RK-26).
- `lanes/elec/RECORD.md` line 223 says O-001 carries one motor. It does not: motors are in O-002 (`human/orders/order-01-bench.md`). Correct it.
- The 24 V to 5 V regulator and the USB cable have no register row (`lanes/bom/findings/T-0037.md`): name the parts so bom can price them.

## Amended by R-20261205-0041-synth (2026-12-05)

From T-0093: a lift stalled on a stack (cup switch failed) puts 139 N at the cup and 14 times the working load on an upper bin's shelf (59 N cm motor `[verified, ADR-0005]`, screw efficiency 0.3 `[assumed]`). State the lowest lift motor current the board can set and the force it gives, and propose a limit to `fw`.

## Amended by R-20261205-1516-synth (2026-12-05)

- T-0126: a lift stalled on the top rail puts about 67 N on the follower `[derived from assumed]`; include it with the 139 N at the cup when setting the current limit.
