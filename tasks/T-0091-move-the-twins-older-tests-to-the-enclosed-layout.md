---
id: T-0091
title: Move the twin's own older tests to the enclosed layout
lane: sim
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [simulation/twin/, lanes/sim/findings/T-0091.md]
claimed_by: R-20261205-0126-worker
---

## Goal

T-0063 made the twin the enclosed machine but left `DEFAULT_LAYOUT` on the open wall. Flipping it fails 19 of the twin's own older tests as well as the service's. Move the twin's tests so that only the service tests (app, T-0092) stand between the project and one layout.

## Context

- `lanes/sim/findings/T-0063.md` (what was left and why)
- `simulation/twin/params.py`, `simulation/twin/test_*.py`
- `docs/interfaces/ICD-01-mechanical.md` section 3 (pocket numbering)
- `lanes/sim/LANE.md`, `lanes/sim/INBOX.md`

## Acceptance criteria

- [ ] With `DEFAULT_LAYOUT` set to the enclosed layout locally, every test under `simulation/twin` passes; the finding lists each test changed and why
- [ ] Tests that only make sense on the open wall are either deleted with a reason or pinned to the open layout explicitly
- [ ] `DEFAULT_LAYOUT` itself is not flipped here (the service tests would fail); the finding says exactly what T-0092 must do to flip it
- [ ] `sim-*` and `demo` CI green
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1757-synth from the findings merged on 2026-12-04 (T-0063).
