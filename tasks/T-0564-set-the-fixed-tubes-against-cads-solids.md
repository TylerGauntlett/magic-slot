---
id: T-0564
title: Set the page's fixed tubes against cad's solids in CI, so a tube through a printed wall turns a check red
lane: demo
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0562]
needs: none
outputs: [simulation/blueprint/tubes.py, simulation/blueprint/test_tubes.py, simulation/blueprint/collide.py, demo/components.json, lanes/demo/findings/T-0564.md]
claimed_by: R-20270101-0437-worker-T-0564
---

## Goal

Both tubes at the valve ran through ribs of the board deck and no check saw it, because `demo/build.py --check` compares parts and not runs. After this task a fixed tube that crosses a printed part, or bends tighter than its maker allows, turns a check red.

## Context

- `lanes/demo/findings/T-0555.md` (measured once by a script that is not committed); the runs of kind `tube` under `paths` in `demo/components.json`
- `demo/build.py --check`; T-0554 (sim) sets the bought parts' real shapes against cad's solids and leaves tubes out: use its way of reading the solids if it has merged

## Acceptance criteria

- [ ] Every tube that does not move is set against cad's solids at its own diameter; each crossing is an error unless it is listed with an owner and a reason. The tubes on the retriever are named in the output as not checked, or are checked.
- [ ] Each tube's bends are held to its maker's least radius, read from one place with its tag.
- [ ] The valve's two tubes before T-0562 turn it red (in the finding, from one run), and a planted crossing does so in a test.
- [ ] The finding says whether the wires could be held the same way and what it would cost; it does not add them.
- [ ] `demo` stays inside its time limit; `demo` and `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Wires, cords and chains (`lanes/elec/scripts/cable_runs.py` has their lanes).

Created by R-20261230-1001-reviewer (2026-12-30) from the review of T-0555 (#786).
