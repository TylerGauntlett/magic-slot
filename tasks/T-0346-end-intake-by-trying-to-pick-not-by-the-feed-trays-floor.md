---
id: T-0346
title: End intake by trying to pick the last card, not by the feed tray's floor alone
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: [T-0339]
needs: none
outputs: [software/service/pickplace.py, software/service/test_pickplace.py, software/service/STATE_MACHINE.md, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0346.md]
claimed_by: R-20261223-0609-worker-T-0346
---

## Goal

Intake never says the feed tray is empty while a card lies on it, and says so when it is, wherever the tray seats within TH-Y3 (±0.5 mm).

## Context

- `lanes/app/findings/T-0339.md`, "The feed tray is better but not solved": put back 0.3 mm lower, intake ends `input_empty` with the last card
  still on the tray on 40 of 40 walls; 0.3 mm higher, it ends `missed`. Every load of the feed tray is a seating. `lanes/app/tray_floor.py` prints it.
- `pickplace.py` `_pick` (`touch_floor_input`), `SEAT_MM`; `STATE_MACHINE.md` section 4; `test_pickplace.py` `reseat()` shifts a tray's touches.
- Proposed there: within 0.55 mm of the kept floor, try one grip. Vacuum means a card; none means `input_empty`. Suction on the bare tray floor
  is contact physics: `[assumed]`, and B-002 is where it is seen.

## Acceptance criteria

- [ ] A test that fails on `main` first: the feed tray put back 0.3 and 0.45 mm lower and higher, several seeds at 2, 3 and 4 columns; every card
      is filed and the job ends `input_empty`, never `missed`, with nothing `suspect` and `catalog.diff` `{}`.
- [ ] A card that is there but cannot be gripped is not reported as an empty tray without a word: the finding says what the person is told, and a test holds it.
- [ ] The finding says what a cup that seals on the bare tray floor would do (vacuum with no card), and the job does not hang or log a card then.
- [ ] `STATE_MACHINE.md` section 4 and ICD-05 section 3.8 say how intake ends; the `service` and `sim e2e` workflows pass.
- [ ] Finding written with evidence tags, Impacts (a bench row for qa if one is needed), Proposed next tasks and Judgment calls.

## Out of scope

- The retrieved and reject trays (T-0339).

Created by R-20261223-0506-reviewer (2026-12-23) from review of T-0339 (#424).
