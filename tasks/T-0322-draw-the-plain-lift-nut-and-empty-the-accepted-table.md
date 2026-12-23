---
id: T-0322
title: Draw the plain lift nut where ADR-0016 C8 seats it, and empty the collision sweep's accepted table
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0290]
needs: none
outputs: [cad/bought/t8_nut.py, demo/components.json, demo/cad_positions.json, simulation/blueprint/collide.py, lanes/cad/findings/T-0322.md]
claimed_by: R-20261223-0013-worker-T-0322
---

## Goal

The page and the sweep show the nut the lift really gets, and the sweep passes with no accepted exception (gate G2's first criterion).

## Context

- `docs/decisions/ADR-0016-bin-module-mechanics.md` Amendment 3 C8; `lanes/mech/findings/T-0290.md`
- `lanes/mech/section_check.py` block "T-0290": `NUT_FL_D`, `NUT_FL_T`, `NUT_BODY_D`, `NUT_BODY_L`, `NUT_STUB`, `NUT_PCD`
- T-0290 tried exactly this on a scratch copy: 5,735 moves, 0 interferences, 0 accepted; closest the nut comes is 2.85 mm (`tower1`, `HOME`)

## Acceptance criteria

- [ ] `cad/bought/t8_nut.py` draws the plain nut (22 × 3.5 flange, 10.2 barrel, 10 mm one side and 1.5 the other, 15 overall), with C8's sources
      in place of the spring-loaded nut's `[assumed]` outline, and its name and row in `cad/bought/__init__.py` say so.
- [ ] `demo/components.json` `lift-nut`: 22 × 22 × 15 mm, flange up on the arm's top, barrel down in the arm. With the model's flange at −z,
      that is rotation 180° about x and `offset_mm` z 9.5.
- [ ] `collide.py`'s `ACCEPTED` is empty, `python3 demo/cad_sync.py` has been run, and `collide` and `cad-positions` are green on the head.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Drawing the arm itself, its 10.6 mm hole and its counterbores: after T-0318 and T-0319 settle the lift plate it is bolted to.
- The register row (bom).

Created by R-20261222-1522-worker-T-0290 (2026-12-22): the owner the sweep's accepted exception needs once T-0290 is done.
