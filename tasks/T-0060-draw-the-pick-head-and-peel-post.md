---
id: T-0060
title: Draw the pick head and peel-post inserts
lane: cad
phase: F1
status: todo
priority: 2
depends_on: []
needs: none
outputs: [cad/parts/pick_head.py, cad/manifest.lock.json, lanes/cad/findings/T-0060.md]
claimed_by:
---

## Goal

Draw the pick head (P-003) and the three peel-post inserts (P-004) from the head-geometry table in `human/bench/B-002-pick-rig.md`, with a mid-grey surface behind the held card (T-0017). Clearances stay named constants tagged [assumed] until B-003 reports.

## Context

- `human/bench/B-002-pick-rig.md` "Head geometry", `lanes/mech/findings/T-0054.md`, `lanes/vision/findings/T-0017.md`
- `cad/README.md`, `cad/parts/pocket_study.py` as a style example
- `lanes/cad/LANE.md`, `lanes/cad/INBOX.md`

## Acceptance criteria

- [ ] Parts build in CI, fit the A1 (≤ 250 mm) and are in the lock file
- [ ] The switch is worked from a side ramp, the springs run in bores, and every range in the B-002 table is respected; each is checked by an assertion in the part file
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0545-synth from the findings merged on 2026-12-04.
