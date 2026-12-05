---
id: T-0081
title: Check collisions along the replayed motion in CI
lane: demo
phase: F1
status: review
priority: 0
depends_on: [T-0079, T-0068]
needs: none
outputs: [simulation/blueprint/collide.py, simulation/blueprint/test_collide.py, .github/workflows/demo.yml, demo/build.py, demo/README.md, lanes/demo/findings/T-0081.md]
claimed_by: R-20261205-0126-worker
---

## Goal

Prove the replay is possible. Sweep the retriever's real geometry (mast, carriage, beam, head, a held card) through every move in the demo trace and through a generated set of moves that visits every pocket from every other level, against all static parts. Any interference fails CI and names the two parts, the move and the overlap. Geometry library only (for example the CAD kernel's own interference check, or mesh collision); no dynamics.

## Context

- `docs/decisions/ADR-0017-demo-is-the-blueprint.md` (why, and the order of work)
- `lanes/cad/findings/T-0079.md`, the retriever assembly from T-0068, `docs/decisions/ADR-0016-bin-module-mechanics.md` (the arm that could not retract is the case this must catch)
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [x] A test reintroduces the ADR-0015 retract-into-corridor move and the check fails on it
- [x] Clearance margins are reported per move class (travel, plunge, level change, tray release), smallest first
- [x] Runs in CI in under 5 minutes
- [x] `python3 demo/build.py --check` and the `demo` CI job pass; README pictures regenerated if the picture changed
- [x] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- A physics engine or a Blender render (ADR-0017, decisions 4 and 5).
- Anything another lane owns: propose it in the finding.

Created by R-20261204-1250-human-assist from ADR-0017 (Tyler's direction, 2026-12-04).
