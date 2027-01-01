---
id: T-0567
title: Let OP-6's line say what the clearance pass rests on, now that the sweep takes the bought parts as bought
lane: sys
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0554, T-0557]
needs: none
outputs: [meta/order_point.py, lanes/sys/findings/T-0567.md]
claimed_by: R-20270101-0445-worker-T-0567
---

## Goal

`collide.json` carries a block `as_bought` since T-0554: the bought parts at their real shapes, what is allowed to share volume, and which parts have a size nobody has read. OP-6's line in the order-point reading says none of it. After this task the synthesizer reads from that line alone what "the full clearance sweep passes" rests on, before G3 is ticked.

## Context

- `lanes/sim/findings/T-0554.md`, "What the pass rests on" and Impacts; `simulation/blueprint/as_bought.py`, `check()` and `bad()` for the fields
- `meta/order_point.py`, `op6()` and `COLLIDE_FIELDS`, with its own tests (`--test`); ADR-0023 Amendment 1: a missing field is not met, an accepted exception is not a pass

## Acceptance criteria

- [ ] OP-6 is not met when `as_bought` is missing, or has an interference, a stale entry or a model that stands nowhere.
- [ ] An owned misfit (`allowed` with a task as its owner) is judged as Amendment 1 judges an accepted exception, or the finding says why not; the drawn threads are not misfits.
- [ ] The line names how many bought parts are still a box and how many rest on an `[assumed]` size, in one short clause; that alone does not turn it to not met.
- [ ] `python3 meta/order_point.py --test` covers each case; `board` passes.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

Reading the missing sizes (B-002, cad). The sweep itself.

Created by R-20261230-1337-reviewer (2026-12-30) from the review of T-0554 (#792).
