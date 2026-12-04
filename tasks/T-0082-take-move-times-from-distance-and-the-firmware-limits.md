---
id: T-0082
title: Take move times from distance and the firmware limits
lane: sim
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [simulation/twin/, demo/build.py, lanes/sim/findings/T-0082.md]
claimed_by: R-20261204-1852-worker
---

## Goal

Replace the flat 12 s per move. Compute each move's time from its distance on each axis and the speed and acceleration limits in the Klipper configuration (`simulation/klipper/`), plus measured-or-assumed dwell for touch, grip, vent and photo. The twin's clock, the demo and the planner simulation all use it.

## Context

- `docs/decisions/ADR-0017-demo-is-the-blueprint.md` (why, and the order of work)
- `simulation/twin/params.py` (`seconds_per_move`), `simulation/klipper/`, `lanes/app/findings/T-0019.md` and T-0062 (deck-pull times depend on this)
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] One function gives a move's time; twin, demo and planner call it
- [ ] Intake of 100 cards and a 100-card deck pull are re-reported with the new times, against Tyler's accepted speeds (about 30 minutes; overnight)
- [ ] Every limit carries an evidence tag
- [ ] `python3 demo/build.py --check` and the `demo` CI job pass; README pictures regenerated if the picture changed
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- A physics engine or a Blender render (ADR-0017, decisions 4 and 5).
- Anything another lane owns: propose it in the finding.

Created by R-20261204-1250-human-assist from ADR-0017 (Tyler's direction, 2026-12-04).
