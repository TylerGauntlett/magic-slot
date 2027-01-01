---
id: T-0612
title: Settle the window pane: clear or black, printed or cut, and what glues it into the bin
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0570]
needs: none
outputs: [release/print/print-plan.md, release/bom/bom.csv, lanes/cad/findings/T-0612.md]
claimed_by: R-20270101-1838-worker-T-0612
---

## Goal

The five window panes are drawn as clear, and the print plan prints them in black PLA. No guide or parts row says what glues one in. After this task the drawing, the print plan, the parts list and the page say the same, and a glue is named, so that docs can write the step (T-0614).

## Context

- `lanes/qa/cold-read/OP-11-bb13b776991a.md`, gap 3
- `cad/parts/bin_window.py` (its docstring: "print in clear PETG, or cut from 1.5 mm sheet") and `PANE_T` in `cad/parts/bin_shell.py`; plate W17 in `cad/print_set.py`; S-086, S-087 and the glue S-073 in the parts list
- The `OPEN` at the start of chapter 23 in `release/guide/ASSEMBLY.md` and the one in the user manual's chapter 18 (proposed first in finding T-0106)

## Acceptance criteria

- [ ] One material is chosen, with its reason, and the drawing's text, `cad/print_set.py`, the print plan and the parts list agree. If a new material is needed it is a proposed row with a price and a stock reading `[verified: <url>, <date>]`; nothing is ordered.
- [ ] The glue is named by its `S-` number, with what its maker says of the material, or `[assumed]`.
- [ ] If a plate changes, `print slice` is run again for it and its figures carry no `~`.
- [ ] `cad`, `bom`, `demo`, `release checks` and `board` pass.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

The guides' steps (T-0614). The window's shape.

Created by R-20270101-1704-reviewer (2027-01-01) from the review of T-0570 (#878), the cold read for OP-11. It holds the order point.
