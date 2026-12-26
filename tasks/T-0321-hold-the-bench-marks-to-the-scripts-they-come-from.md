---
id: T-0321
title: Hold B-002's homing and cover-loop marks to the scripts they come from, so a changed script turns the page red
lane: qa
phase: F1
status: review
priority: 3
model: opus
depends_on: [T-0288]
needs: none
outputs: [lanes/qa/release_checks.py, .github/workflows/release-checks.yml, lanes/qa/findings/T-0321.md]
claimed_by: R-20261226-0514-worker-T-0321
---

## Goal

The bench page's marks for TH-H6 and TH-V2 are copied from two scripts, and went stale twice when the scripts moved. The
`release checks` job compares them.

## Context

- `lanes/qa/findings/T-0288.md` (Proposed next tasks; Impacts: fw, elec); `human/bench/B-002-pick-rig.md` steps 29b, 43, 44, 45 and their Record rows
- `lanes/fw/home_overtravel.py` (`GAP_AT_TRIP`, the relief, `MARGIN_WANTED`, the ceiling); `lanes/elec/scripts/cover_sensor.py`;
  `lanes/mech/section_check.py` (`WHEEL_X`, `BR_SCREWS`, `CART_PLATE_Z`); `lanes/qa/thresholds.md` TH-H6 and TH-V2

## Acceptance criteria

- [x] `release_checks.py` fails if TH-H6's 0.43 mm or the 12 mm/s ceiling on B-002 or `thresholds.md` differs from `home_overtravel.py`.
- [x] It fails if TH-V2's opening gaps (14.6 and 15.7 mm), the magnet places or the seated stacks differ from `cover_sensor.py`.
- [x] It fails if step 45's screw places or the thickness it says the bridge is drawn for differ from `section_check.py` (T-0319 moves the last).
- [x] The job runs when any of those scripts changes. A planted fault for each is shown red by `release_checks.py --test`.
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Changing any mark

Created by R-20261222-1411-reviewer (2026-12-22) from T-0288's review.
