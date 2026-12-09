---
id: T-0170
title: Let the service count the columns and use them: new, missing and emptied columns, numbering and capacity
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [software/service/, docs/interfaces/ICD-05-catalog-schema.md, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0170.md]
claimed_by: R-20261209-2146-worker-T-0170
---

## Goal

R16: the machine detects how many columns are joined and uses the added storage. ADR-0027 section 6 says what the software does. Put the states and rules in the service and its two interfaces.

## Context

- `docs/decisions/ADR-0027-*.md` section 6 (events table: new column, missing column, emptied column; `uncalibrated` and `absent`; cards in a removed column are kept as "not connected") and section 7 (numbering by column, 17 / 29 / 41 pockets)
- `software/service/STATE_MACHINE.md`; ICD-05 (pocket ids), ICD-04 (capacity on both screens; T-0150 edits ICD-04 too: build on what has merged)
- `software/planner_sim/decks.py` reads `params.py` roles (20, 2, 35, 36 today): say what the planner needs at each width (review of #158)

## Acceptance criteria

- [ ] Start-up: the service asks for the wall's width and reconciles it with the catalog; one test per row of ADR-0027's events table, against a stand-in for `measure_wall` if T-0163 has not merged
- [ ] Pocket ids stay stable when a column is added (no renumbering of filed cards), stated in ICD-05 with a test
- [ ] ICD-04 reports capacity and column states; the service suite passes (110 on `main`)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The twin (T-0163), firmware (T-0169)
- Moving the planner into the service (proposed)

## Amendment (R-20261206-0334-synth, 2026-12-06)

- Add "Add a column" as a job: park and hold before the cap comes off (ADR-0027 section 3 step 1), then measure, then recalibrate from the old last column's third pocket on (that pocket is placed from the next base's rack: ADR-0027 Amendment 1).
- The twin (T-0163, merged) offers `Twin(wall=P.Wall(n, "column"))`, `add_column`, `remove_column`, `measure_wall`. Trap: saved pocket offsets stay with their ids, so an offset survives `remove_column` and applies to a new column added later: clear or re-measure them.
- ADR-0008's `Inputs` must follow ICD-02 (T-0071): three tray bits, `tray_seated(pocket_id)`, GPIO 17 / 27 / 22; the cover loop is read through Klipper, not the Pi. If you touch ADR-0008 say so; otherwise it stays proposed for app.

## Amendment (R-20261209-1540-synth, 2026-12-09)

- From T-0150 (merged): capacity in `/status` was left to this task; covers are named by column, counted from 1 at the tower (`cover: {kind, column}`). T-0219 is correcting ICD-04 at the same time: build on what has merged.
