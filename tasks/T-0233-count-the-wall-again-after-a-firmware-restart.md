---
id: T-0233
title: Count the wall again after a firmware restart the service recovers from
lane: app
phase: F1
status: claimed
priority: 1
model: opus
depends_on: []
needs: none
outputs: [software/, simulation/e2e/, docs/interfaces/ICD-04-app-api.md, lanes/app/findings/T-0233.md]
claimed_by: R-20261210-1430-worker-T-0233
---

## Goal

Since T-0223 (merged, #257) the firmware forgets its wall count at start-up, firmware restart included, and holds an unmeasured wall to the two-column starter. The service does not count again after a firmware restart it recovers from inside a cycle, so pockets in the third and fourth columns are then refused. Make it count, and take the four replayed streams off the allow-list.

## Context

- `lanes/fw/findings/T-0223.md` (Impacts on app), ICD-03 section 1 `MEASURE_WALL` and section 2
- `simulation/e2e/replay.py`: `KNOWN` lists four firmware-restart streams (three and four columns) that Klipper refuses today
- `software/` `STATE_MACHINE.md` section 11 (T-0170): the service counts after the start-up `HOME` and when the covers close
- T-0226 (ready, same lane) edits the wall check too: do not start both at once

## Acceptance criteria

- [ ] After any recovery that ends in `HOME` following a firmware restart or a shutdown, the service sends `MEASURE_WALL` before any move beyond the starter, and handles `E_WALL_COUNT` as at start-up; a test fails without it
- [ ] The `KNOWN` entry in `simulation/e2e/replay.py` is deleted and all replayed streams are accepted by Klipper at two, three and four columns (`sim e2e` green)
- [ ] `STATE_MACHINE.md` and, if the API's states change, ICD-04 say the same
- [ ] `pytest software` and `simulation/e2e` pass; `COVERAGE.md` regenerated if its check asks
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The calibration job and the three wall-check gaps (T-0226); the twin holding the starter (sim, proposed)
