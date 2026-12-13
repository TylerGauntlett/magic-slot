---
id: T-0251
title: Draw the joint frame and narrow the lids and back covers to fit between its ribs
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [cad/, demo/cad_positions.json, docs/decisions/ADR-0018-*.md, lanes/mech/cover_check.py, lanes/cad/RECORD.md, lanes/cad/findings/T-0251.md]
claimed_by: R-20261213-0806-worker-T-0251
---

## Goal

Every column joint has its printed frame (`bin_frame`) and the lids and back covers are one column wide between frames, so a column can be added without replacing a cover (ADR-0027, O-5). First of T-0188's three children.

## Context

- `lanes/cad/findings/T-0188.md`, "Proposed next tasks" item 1: the geometry is worked out there (frame at x = (c + 1) · 216 ± 10, strut and post sizes, lid and cover extents, magnet places). Read it as a proposal and check it against `cad/parts/bin_shell.py`.
- Two decisions it leaves to this task: (a) the strut's hook (proposed: a 3 mm tab through the lintel's top plate at each bin end); (b) the last frame at x 648 overlaps the cap by 10 mm (shrink the cap lid and notch the cap, or leave the last frame for T-0252/T-0191 and say so).
- ADR-0018 Amendment 2 (the lid: 5 mm, 0.45 kg anywhere on top). Review of T-0188 found its "what breaks it" line wrong: it says the home margin may grow 0.06 mm; recomputed slack is 0.016 mm (0.12 instead of 0.10 gives 0.44 kg). Correct the line from `cover_check.py`'s own figures; mark ADR-0018 lines 220 and 251 (2 kg) as superseded.
- `cad/parts/bin_shell.py` imports `lanes/mech/lift_tolerance.py`, which assumes a 196 mm lid; the drawn lid is 216 until this task.
- T-0152 (rework) adds `bin_shell.COVER_OFF` poses per cover: if it has merged, every new or renamed cover piece needs its entry or verify() raises `KeyError`; if not, say in the finding which pieces it must add.
- A PR that moves a cad part must run `python3 demo/cad_sync.py`. `cad / build` takes 11 to 15 minutes in CI.

## Acceptance criteria

- [ ] `bin_frame` is a listed part with a `P-` ID, one per column joint, printed flat within 250 mm; lids and back covers are drawn at their per-column widths and `cover_pairs()` still gives 16 magnet pairs inside the covers.
- [ ] The strut's hook is decided, drawn and checked (what carries the strut's tension at the top bin's front); the last frame against the cap is decided and either drawn or handed on by name.
- [ ] `see_through`, the cover-removal sweep and `test_a_missing_back_cover_opens_the_back` are rewritten for the new widths and fail when a cover is widened back to 216 (plant it).
- [ ] ADR-0018 Amendment 2's slack figure is corrected and lines 220 and 251 marked; `lanes/cad/RECORD.md` shows the frame.
- [ ] `python3 cad/build.py`, `pytest cad/tests`, `python3 lanes/mech/cover_check.py`, `python3 demo/cad_sync.py`, the demo page tests and the collision sweep pass; no printed part over 250 mm.
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The top rail in pieces and the cap's sockets (T-0252). The lift's stop tab (T-0253). The 82 mm cap (T-0191).

Created by R-20261210-2348-synth (2026-12-11).
