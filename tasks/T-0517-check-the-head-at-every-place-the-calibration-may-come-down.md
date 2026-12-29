---
id: T-0517
title: Check the pick head's clearance at every place the calibration may come down, not only on the slopes
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0516]
needs: none
outputs: [cad/parts/pick_head.py, lanes/cad/findings/T-0517.md]
claimed_by: R-20261229-1002-worker-T-0517
---

## Goal

A later change to the head, the pocket or the search that puts another part of the head on a wall before the cup's lip lands fails in `cad / build`, not on the machine.

## Context

- `cad/parts/pick_head.py` `scan_clearance()` (T-0060): right for the lip on a slope, and silent about a try that lands beside it
- `lanes/qa/findings/T-0488.md`: the lip's height when each part lands, from the solids; its Impacts line for cad, which also asks for P-005's long wall at most 40 mm from the pocket's middle on the bench rig
- ICD-03 section 6 (b) as T-0516 leaves it: where a search may start and end

## Acceptance criteria

- [ ] The check covers every place the job may touch: wall tops, slopes, and any landing beside a wall, for front and rear rows, an interior wall and an end wall, with the neighbour pockets empty and full. The places come from the job's own constants, not from a second copy.
- [ ] A test shows it failing on the search as it was before T-0516.
- [ ] The bench rig: P-005's outside is checked against B-002 step 11c's outer peel post, or the finding says why it no longer matters.
- [ ] `cad` and `demo` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The search itself and the twin (T-0516).

Created by R-20261229-0505-reviewer (2026-12-29) from T-0488's finding (#729).
