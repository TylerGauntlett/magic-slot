---
id: T-0537
title: Have the order point count the bought parts that only the demo's list places
lane: sys
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0512]
needs: none
outputs: [meta/order_point.py, docs/decisions/, lanes/sys/findings/T-0537.md]
claimed_by: R-20261231-0225-worker-T-0537
---

## Goal

`op3()` and `op4()` in `meta/order_point.py` read cad's assembly manifest only. Twelve bought parts are placed by `demo/components.json` alone and eleven of them are boxes, so both lines read met without seeing them,
although ADR-0023's OP-3 also asks that "`demo/components.json` places no part the manifest does not". After this task the script and the ADR say the same thing.

## Context

- `lanes/demo/findings/T-0504.md`, Evidence (the row on OP-3 and OP-4) and Impacts
- ADR-0023, the rows OP-3 and OP-4, and its Amendment 2 (OP-5: parts without a cad instance stay typed twice); `meta/order_point.py` (`op3`, `op4`), `python3 meta/order_point.py --test`
- T-0535 and T-0536 draw the parts; this task only makes the script count them

## Acceptance criteria

- [ ] Decided and recorded in ADR-0023: whether a bought part only `demo/components.json` places must have a model before the order point (OP-4), and whether OP-3's second clause stands, or is amended the way Amendment 2 did for OP-5.
- [ ] OP-3 and OP-4 read what the ADR then says. If parts without a model count, the line names them.
- [ ] A self-test plants a part placed by `demo/components.json` alone and without a model, and sees the line the ADR names read `not met`; without it, met.
- [ ] `board` passes. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Drawing any part. OP-7 (T-0512).

Created by R-20261229-1643-reviewer (2026-12-29) from review of T-0504 (#750).
