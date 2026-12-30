---
id: T-0518
title: Count the pick's chance error and a tray's own 2 mm, with its sign, in where the twin's held card hangs
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0493]
needs: none
outputs: [simulation/twin/, lanes/sim/findings/T-0518.md]
claimed_by: R-20261230-0913-worker-T-0518
---

## Goal

Since T-0493 a held card in the twin hangs off its cup by what was off at the pick (`Twin.hang_mm`), but two parts are still left out or added without a sign:
the pick's chance error (`place_error_mm`, ±0.75 mm a visit, ADR-0003), which the twin has at the place only; and how far out a tray stood,
which `_landing` adds as a plain amount for the source and for the target, so a card put back into the tray it came from counts 4 mm off instead of 0.

## Context

- `lanes/sim/findings/T-0493.md`: "Proposed next tasks", first two lines, and "Judgment calls", third row
- `simulation/twin/twin.py`: `_off_centre`, `_landing`, `_rise_takes`, `card_in_view`, `carry_offset_mm`; `simulation/twin/test_track_stall.py`, last test (it holds today's rule and will change)
- ADR-0003 (the placing budget), ICD-01 section 4

## Acceptance criteria

- [ ] The hang includes the error the cup really had at the pick, and draws no new random number; a test holds that two visits' errors of opposite sign, both at their most, still go in on a sound wall.
- [ ] A tray's own offset enters with its sign at the pick, the place and over the camera; a test holds that a card put back into the same tray, still out by the same amount, counts 0 off along the reach.
- [ ] The finding lists every seeded scenario of `simulation/e2e` whose course changed and why the new course is right. No pass mark changes.
- [ ] `sim twin`, `sim e2e`, `sim-klipper` and `demo` pass on the pull request.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- A pile that does not lie in the middle of its pocket, or that the cup drags: B-002 decides.

Created by R-20261229-0622-reviewer (2026-12-29) from T-0493's finding (#730).
