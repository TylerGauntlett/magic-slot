---
id: T-0611
title: Let the sweep's own test take an owned misfit of a bought part as "OP-6 not met", so that an entry in KNOWN does not turn collide red
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0567]
needs: none
outputs: [simulation/blueprint/test_collide.py, simulation/blueprint/collide.py, lanes/sim/findings/T-0611.md]
claimed_by: R-20270102-1802-worker-T-0611
---

## Goal

Since T-0567, `op6()` in `meta/order_point.py` reads `as_bought` and is not met for a misfit that a task owns. The last line of `test_the_sweep_says_what_op6_asks` expects not met only for `accepted` and `interferences`. So the next entry in `KNOWN` (`simulation/blueprint/as_bought.py`, empty today) would turn `collide` red, although letting a misfit through is what `KNOWN` is for. After this task the test and the reader agree.

## Context

- `lanes/sys/findings/T-0567.md`, Impacts and Proposed next tasks
- `meta/order_point.py` `as_bought_problems()`; `simulation/blueprint/test_collide.py` `test_the_sweep_says_what_op6_asks`; the comment in `simulation/blueprint/collide.py` that lists the fields OP-6 reads

## Acceptance criteria

- [ ] The test expects not met also when `as_bought_problems(doc["as_bought"])` is not empty, and a planted `KNOWN` row shows that the test passes with it and OP-6 is not met.
- [ ] The comment in `collide.py` names `as_bought` among the fields OP-6 reads.
- [ ] `demo` (its job `collide`) and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- What the sweep checks, and OP-6's reading of it.

Created by R-20270101-0816-reviewer (2027-01-01) from the review of T-0567 (#859). Holds nothing at the order point while `KNOWN` is empty.
