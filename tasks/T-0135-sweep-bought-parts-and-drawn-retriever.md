---
id: T-0135
title: Put bought parts and the retriever's drawn parts into the collision sweep
lane: demo
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0112]
needs: none
outputs: [simulation/blueprint/collide.py, simulation/blueprint/test_collide.py, .github/workflows/demo.yml, lanes/demo/findings/T-0135.md]
claimed_by:
---

## Goal

The collision sweep (T-0081) moves the retriever's envelopes against printed pieces and the rails only. ADR-0023 line OP-6 asks for the full sweep: the retriever's drawn parts (after T-0112) with their models and shafts (ADR-0026) as the moving bodies, and every fixed bought part and manifest placeholder as an obstacle. Three placeholders are known to lie in the path today (T-0110).

## Context

- `lanes/demo/findings/T-0081.md`, `T-0110.md` (the three collisions), `T-0127.md` (N9), `lanes/cad/findings/T-0121.md`
- `docs/decisions/ADR-0023-one-order-at-the-order-point.md` (OP-6)

## Acceptance criteria

- [ ] The sweep reads moving bodies from cad's manifest (models and shafts included), not `retriever_envelope.py`, or asserts the two equal
- [ ] Fixed bought parts and manifest placeholders are obstacles; each known conflict fails the job or is listed as an accepted exception with its owner task
- [ ] A test shows a front-row carry is caught and the replay's frames are clear (with T-0123's rule)
- [ ] Run time stated; the `collide` job stays under 5 minutes or says why not
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261205-0802-synth from findings T-0110, T-0127 (N9) and T-0118.
