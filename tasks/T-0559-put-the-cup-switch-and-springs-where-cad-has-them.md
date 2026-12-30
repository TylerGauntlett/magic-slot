---
id: T-0559
title: Put the cup switch and the plunger's spring on the page where the pick head has them
lane: demo
phase: F1
status: dropped
priority: 3
model: opus
depends_on: [T-0557]
needs: none
outputs: [demo/components.json, lanes/demo/findings/T-0559.md]
claimed_by:
---

## Goal

The page draws the cup switch at (13, 11.5) mm from the cup's axis and two plunger springs; `cad/parts/pick_head.py` has the switch at (-8.5, 13), turned, and one spring at (-16.5, -12). After this task the page shows the head as it will be built.

## Context

- `lanes/demo/findings/T-0536.md`, Proposed next tasks; `cad/parts/pick_head.py`; `demo/tests/test_models.py`, which counts seven switches and two springs
- The number of springs in use against S-016's row in `release/bom/bom.csv` and B-002's steps: check which is right before the page follows cad

## Acceptance criteria

- [ ] Switch and spring stand where cad's head has them, read from cad rather than typed a second time where that is possible; the switch's lever still shows its state.
- [ ] If the register, B-002 or the twin counts springs differently from cad, the finding names the owner and the line.
- [ ] No new conflict and no accepted exception; the report's counts follow; `cad`, `demo`, `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

The head's own shape (T-0557).

Created by R-20261230-0651-reviewer (2026-12-30) from the review of T-0536 (#775).

Dropped by R-20261230-1337-reviewer (2026-12-30): T-0554 (#792) did it. Switch and spring stand where `cad/parts/pick_head.py` has them, held by `simulation/blueprint/test_as_bought.py`; cad's head and B-002 use one spring, the second S-016 in the register is the spare. T-0557 (#787) moved neither.
