---
id: T-0447
title: Dig onto the scratch pocket of the card's own level when one card is brought out or a pocket is set down
lane: app
phase: F1
status: review
priority: 3
model: opus
depends_on: [T-0196]
needs: none
outputs: [software/service/pickplace.py, software/service/jobs.py, software/service/test_pickplace.py, software/planner_sim/DECKS.md, lanes/app/findings/T-0447.md]
claimed_by: R-20261228-0545-worker-T-0447
---

## Goal

The service's single-card moves use the scratch pocket on the level they work on, so a dig never crosses the lift tower for nothing.

## Context

- `lanes/sim/findings/T-0196.md` (Evidence, Impacts app): scratch is 2 (bottom) and 8 (top) since #558. `Machine.retrieve` takes `self.scratch[0]`, now the bottom one, so a
  two-card dig from the **top** level went from 48 s to 78 s `[derived from assumed: twin]` (from the bottom level 84 s to 61 s). Lists of cards are not affected: `retrieval._aside` picks by level
- The same first-in-the-list choice: `reverify`'s `hold` and `spare`, `_set_down_for_count`, `_set_down_for_calibration`, the step aside from the retrieved tray. The twin's `controller.py` already picks by level
- `Machine.retrieve` finds an interrupted dig by counting that same pocket: after a `Stop` it must look where the dig really went, not where it would go now
- `software/planner_sim/DECKS.md` was not regenerated: its times predate the two-speed touch and its label "(today)" stands at the old pair

## Acceptance criteria

- [x] Each place above takes the scratch pocket of the source's level, and the other one only when that one is full or in doubt; a test shows a top-level dig with no level change
- [x] A dig stopped halfway (error, power cut) is still finished from the pocket the cards are in, on both levels, by a test
- [x] `DECKS.md` regenerated with its own script and labels; `service`, `sim twin` and `sim e2e` green on the pull request
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The list planner (`retrieval.py`)

Created by R-20261225-0436-reviewer (2026-12-25).
