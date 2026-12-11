---
id: T-0254
title: Seat both D2F switches as the datasheet reads: the Z home case and the tray nose
lane: cad
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0253]
needs: none
outputs: [cad/, demo/cad_positions.json, lanes/mech/section_check.py, lanes/cad/findings/T-0254.md]
claimed_by:
---

## Goal

The two switch seats are drawn for the Omron D2F as T-0228 read it, so the Z home switch trips where ICD-01 says and the tray switch opens before the tray is 0.5 mm out.

## Context

- `lanes/mech/findings/T-0228.md` (decision and "for cad" items 1 and 4): the Z home case 1.75 mm higher with its hinge to the rear (tip at Y_bin 179.85); the tray nose an M2 × 8 grub screw in the drawn boss; the tray lever drawn at its free position and pressed from `rd_tip`.
- `lanes/mech/section_check.py` keeps T-0182's placement under `T0182_*` names so cad's imports did not move in a mech pull request: adopt the read names and delete the `T0182_*` ones here (this file is in `outputs` for that only).
- `cad/parts/beam_root.py`, `cad/parts/bin_shell.py` (still uses `S.tip_lo`), `demo/cad_positions.json:2515,2532,2549`.
- The hinge position (1.0 in, 0.5 up) is `[assumed]`; the sheet does not dimension it. Draw so that a hinge 0.5 mm either way still seats.

## Acceptance criteria

- [ ] `cad/bought/d2f.py`'s lever, the Z home seat and the tray seats use the read figures from one place; `section_check.py` has no `T0182_*` name left and passes.
- [ ] The demo shows the Z home lever pressed at travel height and the tray levers at their drawn states (`python3 demo/cad_sync.py`).
- [ ] A test fails when the Z home case is put back 1.75 mm lower or the nose screw back to 6 mm.
- [ ] `python3 cad/build.py`, `pytest cad/tests`, `python3 lanes/mech/cover_check.py`, `python3 demo/cad_sync.py`, the demo page tests and the collision sweep pass; no printed part over 250 mm.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The wall-end leaf (T-0255). Bench steps (T-0234).

Created by R-20261210-2348-synth (2026-12-11).
