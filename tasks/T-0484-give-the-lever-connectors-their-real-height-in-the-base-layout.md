---
id: T-0484
title: Give the lever connectors in the bases' combs their real height, standing on end, in the base layout check
lane: mech
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0478]
needs: none
outputs: [lanes/mech/base_layout.py, lanes/mech/findings/T-0484.md]
claimed_by: R-20261229-0033-worker-T-0484
---

## Goal

`lanes/mech/base_layout.py` checks the bases with the connectors that are really there. Today it takes both combs as 8 mm tall, the height of the comb's wall; since T-0478 a connector stands on end in its cell and
is 18.6 to 18.8 mm tall, with its wires turning over above it.

## Context

- `lanes/cad/findings/T-0478.md`: Evidence (the 221-413 and 221-412 rows), Impacts (mech)
- `cad/parts/bin_shell.py`: `LEVER_CELL`, `LEVER_BODY`, `LEVER_WIRE`, `lever_checks()`
- `lanes/mech/base_layout.py`: `comb()` and the two rows "lever connectors, floor comb" and "lever connectors, deck comb"

## Acceptance criteria

- [ ] Both rows take their height from `LEVER_BODY` and the room for the wires from `LEVER_WIRE`, not from a second copy of the numbers; the rows' words say that a connector stands on end.
- [ ] The layout check passes with the taller bodies, or the finding names what is in the way and what was moved.
- [ ] Any table that prints these rows is regenerated, and the workflow that runs the script passes.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- More cells for the connectors that lie loose (finding T-0243).

Created by R-20261227-0851-reviewer (2026-12-27) from review of T-0478 (#643).
