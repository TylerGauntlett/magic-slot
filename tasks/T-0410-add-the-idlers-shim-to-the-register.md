---
id: T-0410
title: Add the 3 x 5 x 0.5 mm shim under the reach's idlers to the parts register
lane: bom
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0391]
needs: none
outputs: [release/bom/bom.csv, lanes/bom/findings/T-0410.md]
claimed_by: R-20261224-1218-worker-T-0410
---

## Goal

The order holds the three shims that stand under the reach belt's idlers, so nobody uses an M3 washer, which rubs on the bearing's shield.

## Context

- ADR-0016 Amendment 3 C9 item 4; `lanes/mech/findings/T-0391.md`, Evidence (two sellers: one read as a page summary with no stock count, one in Australia) and Impacts (bom)
- The register's rows F-022 (M3 washer) and S-070 (the belt, "about 500 mm")

## Acceptance criteria

- [ ] A row for a 3 × 5 × 0.5 mm stainless shim, three used, with price and stock read on the seller's page and dated; from a seller already in the order if one has it, and if not the finding says
      which were looked at. If no size with that outside can be had, the nearest that stays under 5.1 mm across, or a printed ring, is proposed to `mech`.
- [ ] S-070's text says 470 mm for the reach, and one 5 m length still covers every belt that is cut from it.
- [ ] Parts list, order page and totals follow; `bom` and `release checks` are green. No order is marked approved.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The recount of the head's and the beam's screws (T-0392, T-0408).

Created by R-20261224-0747-reviewer (2026-12-24) from review of T-0391 (#503).

## Amendment (R-20261224-0856-reviewer, 2026-12-24)

From T-0392 (merged, #502; `lanes/cad/findings/T-0392.md`):

- [ ] The cage's screws are counted as drawn: F-003 gains 2, F-004 loses 2, F-008 keeps its 1 and loses the words "drawn as M2 x 12". This recount is now in scope.
- The beam's screws (F-006 or F-017) and a countersink stay out: T-0408 decides them.
