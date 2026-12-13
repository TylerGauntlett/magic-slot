---
id: T-0255
title: Close what review left in the Z home ride and re-size the wall-end leaf for the lever as read
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/mech/section_check.py, lanes/mech/lift_tolerance.py, docs/interfaces/ICD-01-mechanical.md, docs/decisions/ADR-0016-*.md, lanes/mech/RECORD.md, lanes/mech/findings/T-0255.md]
claimed_by: R-20261213-0816-worker-T-0255
---

## Goal

The Z home lever's "rides the ceiling and never trips" holds with everything that moves the ceiling counted, and the wall-end switch's leaf works with the D2F lever as read.

## Context

- `lanes/mech/findings/T-0228.md` and its review in `sync/runs/R-20261210-2348-synth.md`.
- Review found: (1) the "never trips" row and ICD-01's "0.32 mm short at worst" leave out lid sag, bin-floor flatness and tilt and bin-height tolerance (T-0198's terms): count them, or state that fw never reads Z-STOP at travel and name the macro line that shows it; (2) `lift_tolerance.py:158` `LEVER_Y = 181` (tip is 179.85) and `:207` "y 180 to 195" are stale; (3) OP ≥ 5.9 mm has no allowance for measuring OP; (4) `SW_LEVER_L` 12.8 from a hinge 1.0 in cannot reach A at 13.95: the `[assumed]` hinge is inconsistent (0.06 mm interference admitted): sweep the hinge across its plausible range (ladder rung 3) and name the value that breaks the seat; (5) stale M2 × 6, 0.25 feeler and y 180 in ADR-0016 lines 751, 752, 768, 782 and `section_check.py:1100`; (6) ICD-01's wall-end row carries both −13.8 and −15.95.
- The leaf: with A at Z_bin −15.95 and lever arm 7.55 it puts 1.26 N on the lever at the hard stop against 1.02; four sections were tried (2.0 × 6, 1.8 × 8, 1.8 × 6, 2.0 × 5). Look at the stop distance or the leaf's height (T-0180).
- Evidence tags in allowed forms only: T-0228 left `[verified: D2F_SHEET p. 5 …]` (URL by constant), `[superseded: …]`, `[derived from verified]` and an undated tag on `SW`.
- T-0246 and T-0254 also edit `section_check.py`; T-0247 also edits ICD-01 and `lift_tolerance.py`: merge `main` before you push.

## Acceptance criteria

- [ ] `section_check.py`'s ride row counts every term that moves the ceiling (or the fw statement is cited), and fails when one is planted past its limit; ICD-01 section 4 gives the same margin.
- [ ] The hinge sweep is in `section_check.py` with the breaking value named; the OP floor has a stated measuring allowance or the bench step that replaces it is named for T-0234.
- [ ] The wall-end leaf satisfies every T-0180 row with the read lever (force at the hard stop under the lever's limit), or the finding says what must move and proposes the cad task.
- [ ] The stale lines in (2), (5) and (6) are corrected; tags are in allowed forms.
- [ ] `python3 lanes/mech/section_check.py`, `lanes/mech/lift_tolerance.py` and `pytest simulation/twin` pass. Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Drawing anything in `cad/` (T-0253, T-0254). The 0.45 kg lid figures in mech's files (T-0247).

Created by R-20261210-2348-synth (2026-12-11).
