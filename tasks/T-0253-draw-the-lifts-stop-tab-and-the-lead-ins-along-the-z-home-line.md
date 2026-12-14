---
id: T-0253
title: Draw the lift's stop tab under the tower lid and the lead-ins along the Z home line
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0251]
needs: none
outputs: [cad/, demo/cad_positions.json, lanes/cad/findings/T-0253.md]
claimed_by: R-20261214-1412-worker-T-0253
---

## Goal

The drawing has what the lift's home relies on: a stop tab under the tower lid that slides down only and is set at assembly (ADR-0016 Amendment 4 D4, T-0198), and a line the Z home lever can ride without catching (T-0228). Third of T-0188's children.

## Context

- `lanes/cad/findings/T-0188.md`, "Proposed next tasks" item 3 (tab on an arm from the tower socket, two vertical slots, underside from the ceiling plane down 1.5 mm and no higher, the 2 mm recess in `bin_tower_lid`, the beam band's envelope).
- **T-0228 moved the tab**: Y_bin 180 → 178.8 with 1.5 mm lead-ins, and asks for 1.0 mm × 45° lead-ins along Y_bin 178.8 to 181 on every edge the lever crosses (bin floors, lids, ribs), with gaps of 2 mm or less (`lanes/mech/findings/T-0228.md`, items for cad; `lanes/mech/section_check.py`). T-0188's finding predates it: where they differ, T-0228 and `section_check.py` win.
- ICD-01 section 4 (the home budget closes with 0.15 to 0.28 mm to spare only with this tab set against column 0).

## Acceptance criteria

- [ ] The tab, its arm and slots and the lid's recess are drawn; a test shows the tab cannot sit above the ceiling plane and can slide down 1.5 mm; the beam band's envelope clears it.
- [ ] Lead-ins are drawn on every edge the Z home lever crosses at travel height, and a test walks the lever's line across the wall at two, three and four columns and fails on a step without a lead-in or a gap over 2 mm.
- [ ] `python3 lanes/mech/section_check.py` and `lanes/mech/lift_tolerance.py` still pass against the drawn positions.
- [ ] `python3 cad/build.py`, `pytest cad/tests`, `python3 lanes/mech/cover_check.py`, `python3 demo/cad_sync.py`, the demo page tests and the collision sweep pass; no printed part over 250 mm.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Moving the switch's own seat (T-0254). Changing mech's figures (propose it).

Created by R-20261210-2348-synth (2026-12-11).

## Amendment (reviewer R-20261214-0011-reviewer, 2026-12-14): rework, merge-only

#341 met every criterion with green CI but conflicts with T-0252 (#339, merged first) in `cad/parts/bin_shell.py`
and `cad/manifest.lock.json`. Start from branch `task/T-0253` (do not redo the work):

- [ ] Merge `main`; `build_frame()` keeps T-0252's `frame_rib()` and this task's two lead-ins (disjoint in y).
- [ ] `python3 cad/build.py --update-lock` (coupon lock too if it moves); `pytest cad/tests` passes, including
      `test_zhome_line.py` walking the lever under frames that now carry the rib and over the cut top rail.
- [ ] The finding gains one line saying the walk was re-run after T-0252.
