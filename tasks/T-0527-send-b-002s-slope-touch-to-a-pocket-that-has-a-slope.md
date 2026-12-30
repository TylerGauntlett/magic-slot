---
id: T-0527
title: Send B-002's touch on a slope to a pocket that has a slope, and say how far its wall may reach
lane: qa
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0522]
needs: none
outputs: [human/bench/B-002-pick-rig.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0527.md]
claimed_by: R-20261230-1751-worker-T-0527
---

## Goal

B-002 step 11b can be done as written. Today it has Tyler tape down a B-003 coupon's pocket and touch its lead-in; that coupon has straight walls 5 mm high and no lead-in.

## Context

- `lanes/cad/findings/T-0517.md`, "The bench rig": the pocket with the sloped mouth is P-005; its long side must end within 40 mm of the pocket's middle (`pick_head.py` `RIG_OUT_X`), or the outer peel post lands before the lip
- B-002 step 11b and its record row, `lanes/qa/thresholds.md` rows TH-H5 and TH-C1 (its last sentence says the coupon pocket is what TH-H5 touches): find them with `grep -n`
- T-0522 (same page) merges first. T-0525 (same page, same lane) touches other rows. T-0528 (cad) draws P-005; this task does not wait for it

## Acceptance criteria

- [ ] Step 11b, its record row, TH-H5 and TH-C1 name the pocket with the lead-in. No bench page or threshold row still sends anyone to the B-003 coupon for a slope.
- [ ] The step says how to see, before the 30 touches, that the outer peel post passes outside the pocket's long wall, and what to do if it does not.
- [ ] The parts table says which steps need P-005 and that one of the two printed must be free to be taped down.
- [ ] `release checks` and `bom` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Drawing P-005 (T-0528). TH-H5's limits.

Created by R-20261229-1240-reviewer (2026-12-29) from T-0517's finding (#742).
