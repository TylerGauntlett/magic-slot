---
id: T-0422
title: Bring the electrical interface and the cable lengths to the two cable loops as drawn
lane: elec
phase: F1
status: review
priority: 2
model: opus
depends_on: [T-0406]
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, docs/decisions/, lanes/elec/, lanes/elec/findings/T-0422.md]
claimed_by: R-20261224-2011-worker-T-0422
---

## Goal

ICD-02 section 4 and ADR-0016 still put the mast loop behind the lift screw, where no chain on sale fits, and the track loop's fixed end at x 425. T-0406 drew both loops elsewhere. The interface, the
lengths each cable is cut to and the drawing say one thing, before G2 freezes ICD-02.

## Context

- `lanes/cad/findings/T-0406.md` (Impacts: elec; Decisions proposed); `cad/parts/_loops.py` (where each chain lies), `loop_arm.py`, `mast_loop_foot.py`
- ICD-02 section 4 (rows "Track loop" and "Mast loop", the table of cut lengths), `lanes/elec/scripts/cable_runs.py`; ADR-0016, "Across the corridor (Y)" and the row "Where tube and cables run"
- T-0240 and T-0300 edit ICD-02 too: merge `main` first and keep to section 4

## Acceptance criteria

- [x] ICD-02's two loop rows give the drawn ends, lanes, radius and chain (track loop fixed at x 415; mast loop beside the reach motor, 7 × 7 mm, R15, 225 mm of chain); a dated note in ADR-0016 says
      where the mast loop went and why.
- [x] `cable_runs.py` runs along the drawn loops, taking the points from cad where it can, and fails when cad moves them. Every cut length is worked out again; the cup switch's 1,800 mm and the
      Z home pair are named in the finding with their spare.
- [x] The cables' way from the loop arm to the mast loop's foot, behind the track motor, is stated with what holds them, or the finding says what cad must add.
- [x] The fill of the 7 × 7 mm chain is worked out with the outside of the wires in the register, not an assumed one; if it is too full, the finding says what leaves it.
- [x] A cut length that changed is given to `bom` and `docs` as an impact. `elec cables`, `demo` and `cad` pass.
- [x] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Which chain is bought (T-0423); the guide's steps (T-0424); any change to a drawn part.

Created by R-20261224-1219-reviewer (2026-12-24) from review of T-0406 (#511).

## Amendment (R-20261224-1915-reviewer, 2026-12-24)

From T-0415 (merged, #533; `lanes/cad/findings/T-0415.md`, Impacts: elec):

- [ ] ICD-02 section 7, row "Tray switch wires", no longer says "Not drawn: the hollow is closed": the way out is drawn (10 × 8 mm in the bin's left end, 14.4 × 8 mm under both webs, from z 170 up, a ramp at each
      switch window). `cable_runs.py` `TRAY_HOLLOW_Z` follows the hollow's floor, and the three cut lengths (400, 500, 650 mm) are confirmed or corrected.
