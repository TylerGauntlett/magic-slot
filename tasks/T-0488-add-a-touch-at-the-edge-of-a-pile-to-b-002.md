---
id: T-0488
title: Add a touch at the edge of a pile of cards to B-002, the one thing calibrating with cards stored assumes
lane: qa
phase: F1
status: review
priority: 3
model: opus
depends_on: [T-0405]
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/qa/thresholds.md, lanes/qa/pile_edge_points.py, lanes/qa/findings/T-0488.md]
claimed_by: R-20261229-0324-worker-T-0488
---

## Goal

The pick rig shows whether a cup that comes down near the edge of a pile moves its top card, because the calibration job does that in every pocket that holds cards and only an assumption says it is harmless.

## Context

- `lanes/fw/findings/T-0405.md`, "What the twin cannot show" and Proposed next tasks: about 27 mm off centre, 100 loose cards
- ICD-03 section 6 (b), "What lies in a pocket changes no offset": about 1.3 first tries of the wall searches per pocket land on the pile's edge
- `human/bench/B-002-pick-rig.md` stage 2, steps 11 and 11b (touches on the same rig), and its stage 2 record table

## Acceptance criteria

- [x] Stage 2 has a short step beside 11b: where the cup comes down (from `calibrate.py`'s own search points, not recalled), on how many cards, how many touches, at the speeds the job uses, and what to look for. It needs no new part.
- [x] The record table has its row, with a pass mark and where the mark comes from.
- [x] The step says what follows from a fail (for example: calibrate with the pockets empty, or search from nearer the wall) and which lane acts on it.
- [x] `board` and `release checks` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Doing the measurement; any change to the calibration job.

Created by R-20261227-1807-reviewer (2026-12-27) from review of T-0405 (#663).
