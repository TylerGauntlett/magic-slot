---
id: T-0452
title: Read OP-8 as ADR-0023 Amendment 1 has it, so the order point can be met
lane: qa
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/qa/release_checks.py, meta/order_point.py, lanes/qa/findings/T-0452.md]
claimed_by: R-20261225-1718-worker-T-0452
---

## Goal

ADR-0023 Amendment 1 says which machine rows need no instance in cad's manifest. The script still reads the line strictly, so OP-8 cannot be met: it lists screws, glue and wire.

## Context

- `docs/decisions/ADR-0023-one-order-at-the-order-point.md`, Amendment 1 (OP-6 and OP-8); `lanes/sys/findings/T-0220.md`, Impacts
- `manifest_rows` in `lanes/qa/release_checks.py` and its callers; `meta/order_point.py` (OP-6, OP-8); `demo/components.json` (`components`, `paths`, `excluded`)

## Acceptance criteria

- [ ] A machine row counts as accounted for when cad's manifest names it, when a component or run of `demo/components.json` names it, or when its `excluded` reason begins with one of the amendment's five words. The other direction (every bought instance maps to a row) keeps no exemption.
- [ ] A self-test for each of the three ways, for a reason that does not exempt (`small part:`, `thin film:`, "drawn by cad, not here"), and for a missing or unreadable `demo/components.json` (not met, never exempt).
- [ ] OP-8's message lists the rows left; the finding compares them with the ten the amendment names, and with the `order point` workflow's last run.
- [ ] OP-6 still reads the amendment's four fields, a missing one as not met.
- [ ] `release checks` and `board` pass; finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Closing the rows: T-0453 (cad) and T-0222 (demo, the reasons' first words).

Created by R-20261225-1354-reviewer (2026-12-25) from review of T-0220 (#575).
