---
id: T-0196
title: Move the twin's scratch pockets to one per level, with ICD-01 section 3 and the service's tests
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0177]
needs: none
outputs: [simulation/twin/, docs/interfaces/ICD-01-mechanical.md, software/service/test_pickplace.py, lanes/sim/findings/T-0196.md]
claimed_by: R-20261225-0233-worker-T-0196
---

## Goal

The twin, ICD-01 and the service's tests name the same two scratch pockets: by column 2 (bottom) and 8 (top), as T-0094 decided.

## Context

- `lanes/mech/findings/T-0094.md` (Impacts, sim and app); ICD-01 section 3
- `ENCLOSED_ROLES` has scratch 20 and 21 along the wall; decided: 20 and 2 along the wall (8 and 2 by column); pocket 21 (9 by column) becomes storage. `test_icd.py` reads ICD-01's along-the-wall cell: change document and twin in one PR
- `simulation/twin/params.py`: the comment on `TRAY_FLOOR_RISE_MM` ("ICD-01 says 6.0, open") is stale; `software/service/pickplace.py:40` docstring says the same
- T-0177 renumbers the twin by column first; build on it

## Acceptance criteria

- [ ] `ENCLOSED_ROLES`, ICD-01 section 3 and `software/service/test_pickplace.py` agree on the scratch pockets; storage counts 17 / 29 / 41 are unchanged and asserted
- [ ] The two stale tray-floor comments are corrected
- [ ] `pytest simulation/twin`, `pytest software` and the end-to-end suite pass; `sim e2e` is green on the pull request
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The planner choosing the scratch pocket by level (app, proposed)

Created by R-20261206-1016-synth (2026-12-06).

## Amendment (R-20261209-2207-synth, 2026-12-09)

- **From T-0177 (#250):** ICD-01's scratch row reads "8, 9 in use … until T-0196" beside the decided 2 and 8; drop that wording when `ENCLOSED_ROLES` moves → `lanes/sim/findings/T-0177.md`.

## Amendment (R-20261224-0747-reviewer, 2026-12-24)

- **From T-0386 (#504):** `ENCLOSED_ROLES` is read from `docs/interfaces/ICD-01-wall.json`. Move the scratch pockets there (`roles.scratch`) and in ICD-01 section 3's row together, and
  correct `COLUMN_0` in `software/service/test_drawn_wall.py`, which holds today's.
