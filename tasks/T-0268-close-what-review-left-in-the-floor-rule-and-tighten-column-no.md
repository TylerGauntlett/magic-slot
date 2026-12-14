---
id: T-0268
title: Stop the kept floor's reference creeping, tighten pocket.column_no, and tag ICD-05 3.11's figures
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [software/service/, docs/interfaces/ICD-05-catalog-schema.md, lanes/app/findings/T-0268.md]
claimed_by: R-20261214-1546-worker-T-0268
---

## Goal

Review of T-0265 (#309) and T-0229 (#302) left four things in the service and ICD-05. After this task the rule that keeps an occupied pocket's floor cannot drift, and ICD-05 says what the database now always holds.

## Context

- `lanes/app/findings/T-0265.md`, `software/service/pickplace.py` (`Machine.floor_from`, `_keep`), ICD-05 section 3.11
- `lanes/sim/findings/T-0229.md` (Impacts on app: `catalog.new_db` now writes `pocket.column_no`)
- `sync/runs/R-20261211-0948-synth.md` (review of #309)

## Acceptance criteria

- [ ] **The deadband reference no longer ratchets.** Today `top_z` is overwritten on every job while `floor_z` stays, so a land that creeps by less than 0.15 mm a job never moves the floor: review ran land +0.1 mm four times and the recorded depth read 38.2 mm against 37.8. Choose a rule (for example, compare against the land recorded when the floor was last set), state it in ICD-05 3.11 and in `floor_from`, and add a test that fails on the creeping case.
- [ ] `calibration_record`'s and `_own_floors`' docstrings and the `floor_z` comment say what the code does (they still say "touched empty floors only").
- [ ] ICD-05 3.11's 0.15 mm and 0.305 mm carry an evidence tag.
- [ ] `pocket.column_no` is `NOT NULL` in ICD-05 3.2 and the service's schema, or the finding says why it must stay nullable; the count's duration the service shows or assumes follows `simulation/twin/TIMES.md` (about 18 / 49 / 80 s at two, three and four columns `[derived from assumed]`).
- [ ] `pytest software` and `pytest simulation/e2e` pass; `sim e2e` is green on the pull request's head.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Carrying `check_stops` and the calibration error to the app (with T-0261)
- Writing `service_pocket_cal` offsets as each one is accepted (app, proposed)

## Amendment (R-20261214-1504-synth, 2026-12-14)

- **From T-0261 (#342, merged):** ICD-05 section 5's open item "whether `image_ref` captures are kept, and for how long" is answered by ICD-04 2f. Replace the open item with a pointer to 2f.
