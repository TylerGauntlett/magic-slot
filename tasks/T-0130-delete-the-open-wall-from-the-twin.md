---
id: T-0130
title: Delete the open wall from the twin once the service has left it
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0092]
needs: none
outputs: [simulation/twin/, lanes/sim/findings/T-0130.md]
claimed_by: R-20261223-0609-worker-T-0130
---

## Goal

After T-0092 flips the default layout nothing uses the open wall of ADR-0003. Remove it so there is one machine in the twin.

## Context

- `lanes/sim/findings/T-0091.md` (the exact list: `OPEN_WALL_LAYOUT`, `DEFAULT_ROLES`, the three `test_open_wall_` tests, the `conftest.py` fixture, the open-wall line in `test_station_refusals`, the no-station branches in `Twin.visible_printing` and `Controller._look`)
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] Everything on that list is gone and nothing under `simulation/`, `software/` or `demo/` names the open wall
- [ ] `sim-*`, `service` and `demo` CI green; the twin README and the sim report say there is one layout
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261205-0156-synth from finding T-0091.

## Amended by R-20261205-0802-synth (2026-12-05)

- T-0092 is merged: `DEFAULT_LAYOUT` is the enclosed wall and the service no longer uses the open one. This task is ready.
