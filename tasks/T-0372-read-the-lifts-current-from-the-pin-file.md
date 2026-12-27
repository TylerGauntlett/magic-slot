---
id: T-0372
title: Read the lift's run current from the pin file in the stall check, and settle the two motor screws that rest on an assumed hole depth
lane: mech
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [lanes/mech/section_check.py, lanes/mech/findings/T-0372.md]
claimed_by: R-20261227-0851-worker-T-0372
---

## Goal

The lift's stall rows follow the current the firmware really sets, so raising `run_current` turns `section_check.py` red without anyone remembering
to retype 0.31. The two motor screws whose thread depth is assumed have a stated worst case.

## Context

- Review note of T-0336: `LIFT_RUN_A` is typed (0.31), not read from the pin file. Note of T-0344: the stall's first limit is 60 N (the root block's M3
  seats), not 63; of T-0357: friction holds the block with 1.15 to spare on an assumed coefficient of 0.2
- Review note of T-0285: the reach motor's M2.5 × 6 has about three threads on an assumed hole depth; the track motor's depth rests on another
  motor's sheet; the root block's five M3 screws had no drawn length (T-0338 and T-0365 draw the block: read what they left)
- `lanes/elec/scripts/lift_current.py`; ICD-02's pin file as `check_icd02.py` reads it; `section_check.py` blocks "T-0318", "T-0336", "T-0357"

## Acceptance criteria

- [ ] `section_check.py` (or `lift_current.py`, whichever states it once) reads the lift's run current from the file the firmware is built from; a
      changed current is shown turning the stall rows red.
- [ ] Any sentence of ADR-0016 Amendment 3 or `lanes/mech/RECORD.md` that still gives 63 N as the lift's first limit says 60, with T-0344's reason.
- [ ] The reach motor's and the track motor's screws: thread engagement at the least and the most hole depth the sheets allow, each with its tag; a
      row fails if a screw can bottom or holds under two threads. If the sheet cannot be read, a caliper row is proposed to `qa` for B-002.
- [ ] The finding says whether the root block's friction (1.15 to spare) wants a bench reading, and proposes the row to `qa` if so.
- [ ] Evidence tags; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Changing the current (`elec`, `fw`); redrawing a part (`cad`); editing B-002 (`qa`).

Sources: review notes T-0285, T-0336, T-0344, T-0357.

Created by R-20261223-1241-synthesizer (2026-12-23) from the review notes named above.

## Amendment (R-20261223-1910-reviewer, 2026-12-23)

From T-0358 (#472; `lanes/mech/findings/T-0358.md`):

- [ ] The second criterion follows T-0358: the 60 N is the root block's M3 seats **without** washers. With the washers of T-0365 the seats hold twice that and the lift plate's
      63 N is the first limit again; the slow bench reading is held to 57 N for the blow at speed. The sentences say that, not "60".

## Amendment (R-20261224-0734-synthesizer, 2026-12-24)

Two more stale lines in mech's decisions, from the review notes of T-0365 (#478) and T-0371 (#483); correct them with dated notes, changing no decision:

- [ ] ADR-0016 Amendment 2 (about line 473) calls the mast cap "next free ID, P-012"; it is P-027 (ADR-0012 section 7).
- [ ] ADR-0003 line 215 still says a 182 mm lift screw; it is 175 mm since T-0374 (ADR-0016 Amendment 3 C8). `release/bom/bom.csv` S-020 is T-0350's and the guide's table is done (T-0375).

## Amendment (R-20261224-0747-reviewer, 2026-12-24)

- The reach motor's sheet has been read by T-0391 (#503): four M2.5 holes at least 4.0 mm deep, 23 ± 0.1 apart, `[verified: https://www.skysmotor.co.uk/images/upload/File/11HS20-0674S.pdf, 2026-12-24]`,
  a reseller's copy read by OCR (`lanes/mech/findings/T-0391.md`, Evidence). M2.5 × 6 takes 1.5 mm of that and M2.5 × 8 would take 3.5. The screws' criterion uses it, and chooses the length.

Amended by R-20261226-0603-synthesizer (2026-12-26): while in mech's ADRs, add a dated note to ADR-0027 section 4: the air tube is 2.0 m as routed (`cable_runs.py` `tube_run()`, T-0240, C-2063), not the 2,022 mm written before the loops were drawn. A note, not a rewrite; no criterion of this task depends on it.
