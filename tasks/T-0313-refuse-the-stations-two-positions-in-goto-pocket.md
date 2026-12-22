---
id: T-0313
title: Refuse the photo station's two positions in GOTO_POCKET, in the firmware, the twin and ICD-03 together
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0279]
needs: none
outputs: [simulation/klipper/config/machine.cfg, simulation/klipper/test_macros.py, simulation/twin/twin.py, simulation/twin/, simulation/e2e/, docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0313.md]
claimed_by: R-20261222-1944-worker-T-0313
---

## Goal

`GOTO_POCKET POCKET=7` and `POCKET=1` are carried out by `machine.cfg`, and the `TOUCH` that follows probes where there is no
floor and locks the machine until it homes. T-0279 made the twin do the same. A wrong id should be refused before it moves,
as `CAL_TOUCH` does. It changes a contract, so it goes in before ICD-03 freezes at G2.

## Context

- `lanes/sim/findings/T-0279.md` (Impacts: fw; Judgment calls); `machine.cfg` `_GOTO`, `GOTO_POCKET`, `GOTO_STATION`, `CAL_TOUCH`
- `GOTO_STATION` goes through `_GOTO`, so the refusal belongs in the public `GOTO_POCKET` macro, or `_GOTO` must tell them apart
- `simulation/twin/twin.py` `goto_pocket`, `_goto_bare`; `simulation/e2e/test_goto_pocket_order.py`; `simulation/twin/test_enclosed.py`

## Acceptance criteria

- [ ] Both ids answer `E_UNKNOWN_POCKET`, with the same text and at the same place in the order in `machine.cfg`, the twin and
      ICD-03 section 1; the twin's `_goto_bare` and what only it needs go.
- [ ] The streams of `test_goto_pocket_order.py` hold the new answers at two, three and four columns; `KNOWN` stays empty.
- [ ] `sim e2e`, `sim-klipper` and `fw-board` are green; `simulation/e2e/COVERAGE.md` is regenerated.
- [ ] Evidence tags on every number that matters; finding written with Impacts (app, sim), Proposed next tasks and Judgment calls.

## Out of scope

- The station's stored offset in the twin (T-0314)

Created by R-20261222-0802-reviewer (2026-12-22) from T-0279's review.
