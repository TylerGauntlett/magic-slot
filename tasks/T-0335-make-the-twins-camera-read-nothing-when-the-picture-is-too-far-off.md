---
id: T-0335
title: Make the twin's camera read nothing when the picture is off centre by more than ICD-06 allows
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0314, T-0325]
needs: none
outputs: [simulation/twin/twin.py, simulation/twin/test_enclosed.py, lanes/sim/findings/T-0335.md]
claimed_by: R-20261226-2148-worker-T-0335
---

## Goal

The twin now knows how far the cup is from the station's real centre, but `visible_printing` reads the card however far off it is. A
wall photographed before calibration, or after its offset is lost, should fail in the twin as it would on the machine.

## Context

- `lanes/sim/findings/T-0314.md` (Proposed next tasks; the call on off-centre pictures); `simulation/twin/twin.py`
  `visible_printing`, `_placing_error`
- ICD-06 section 1, how far off centre a card may hang (2.63 mm across, 3.38 mm along when T-0314 read it); T-0325 may change what
  section 1a says about an offset

## Acceptance criteria

- [ ] Past ICD-06's limits, read from one place and not typed twice, the camera returns what an unreadable picture returns in the
      service's contract; inside them nothing changes, and no seeded run's random stream moves.
- [ ] A test shows a wall misplaced past the limit failing before calibration and reading after it.
- [ ] `sim twin`, `sim e2e` and `service` pass; evidence tags on every number that matters; finding written with Impacts,
      Proposed next tasks and Judgment calls.

## Out of scope

- The synthetic camera's own picture (`simulation/camera/`)

Created by R-20261222-2311-reviewer (2026-12-22) from T-0314's review.
