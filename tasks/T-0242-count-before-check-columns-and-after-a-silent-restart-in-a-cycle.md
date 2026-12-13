---
id: T-0242
title: Read the firmware's count before `check_columns`, and after a silent restart inside a cycle
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [software/service/, docs/interfaces/ICD-04-service-api.md, lanes/app/findings/T-0242.md]
claimed_by: R-20261213-0743-worker-T-0242
---

## Goal

T-0235 (merged) forgets the wall count on every restart route a card cycle can take. Review found one job that still trusts the old count, and one refused move inside a cycle. Close both.

## Context

- `lanes/app/findings/T-0235.md`; `sync/runs/R-20261210-1827-synth.md` (review of T-0235)
- `software/service/pickplace.py` `check_columns` (about line 534) tests `self.wall_known` without `_count_kept()`. Reproduced at four columns: mark pocket 34 `wall_changed`, `firmware_restart` while idle, run `check_columns`: it sends `GOTO_POCKET 34` with no `MEASURE_WALL`, is refused, returns to `IDLE` with `wall_known` still true, and repeats on every call until a card cycle runs. Reachable from the app (`POST /jobs {kind: "check_columns"}`); `main` behaved the same before T-0235
- A silent restart in mid-cycle before the grip costs one refused `GOTO_POCKET`: the in-cycle recovery homes without reading the count, so `wall_known` stays true until the next cycle
- `wall_status` now makes a firmware read on every `/status` call: say in the finding whether that is wanted, or cache it

## Acceptance criteria

- [ ] Both cases are tests at four columns that fail on today's `main` and pass
- [ ] Every job that sends a move to a pocket beyond the starter goes through one helper that reads the firmware's count first; the finding lists the call sites
- [ ] `STATE_MACHINE.md` and ICD-04 agree with the code where touched
- [ ] `pytest software` and `pytest simulation/e2e` pass; `python3 simulation/e2e/coverage.py --check` is current
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The calibration job (T-0226)
- The twin's own `wall_columns` (sim, T-0245)

Created by R-20261210-1827-synth (2026-12-10).
