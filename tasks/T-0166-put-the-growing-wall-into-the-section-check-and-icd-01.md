---
id: T-0166
title: Put the growing wall into the section check and ICD-01, and find the riding track motor a place that fits
lane: mech
phase: F1
status: claimed
priority: 1
model: fable
depends_on: []
needs: none
outputs: [lanes/mech/section_check.py, docs/interfaces/ICD-01-mechanical.md, docs/decisions/ADR-0027-wall-grows-by-columns.md, lanes/mech/RECORD.md, lanes/mech/findings/T-0166.md]
claimed_by: R-20261205-2328-worker
---

## Goal

ADR-0027 (T-0155, merged) decides how the wall grows: a printed rack in each base and a pinion on a motor riding the cart, rails in per-column pieces, a joint frame per column, a cap with a striker. Review found the motor as placed does not fit and runs off the rack at the last column. This task is the first of the lane work ADR-0027 asks for: it gives every new piece an envelope that a check can fail, fixes the motor's place (which may change the tower and cap widths, a headline figure), and brings ICD-01 in line. `cad` (T-0167) draws from its output.

## Context

- `docs/decisions/ADR-0027-*.md`, all of it; the row "Open before drawing" in its section 1 table and its "What would make us revisit it" clause 5; `lanes/sys/findings/T-0155.md`; `sync/runs/R-20261205-2131-synth.md` (review of #157)
- `cad/parts/retriever_envelope.py:110` (lift motor at −55.65), ADR-0016 line 92; the S-026 page (48 mm body, 24 mm shaft) and the Zoro SS1-20A page (20 mm overall) are in the register and the ADR
- Other review points to settle: the rack curb against the lift motor's sweep (y 196.5 to 238.8 from z −64); the joint frame at "about 250 × 205 mm" against the 250 mm print limit; the 24 V jack placed 38 mm into the trough the cart sweeps; the top rail piece is placed by hand with the joint frame (R15 says the rail extends by joining: make it part of the column or say plainly that it is not)
- `docs/interfaces/ICD-01-*.md` (numbering, travel 649 mm, depth and tray floor are also T-0094's: do not redo T-0094, leave it a clean merge); ADR-0016 B3 and B5 and "Growing the wall"; T-0089 (base layout) now waits on this task and takes ADR-0027 section 5's budget

## Acceptance criteria

- [ ] The riding motor, pinion and rack have envelopes in `section_check.py`; the pinion stays on rack over the whole travel at 2, 3 and 4 columns including the striker; the motor fits under the bins; the rack curb clears the lift motor: each a check that fails if a figure moves
- [ ] If the tower or cap must grow, the new widths (602 / 818 / 1,034 mm today) are stated once, ADR-0027 section 7 and its clause 5 are amended, and the change is flagged as a headline change for `human/REVIEW.md`
- [ ] Rack mesh inside the ±0.75 mm budget across a seam at the stated tolerance; joint frame and post stiffness; cable-loop lanes for 2 to 4 columns: in the script
- [ ] The joint frame prints inside 250 mm in every axis, or is split
- [ ] ICD-01 states numbering by column, travel as a function of the column count, rails in pieces (543 / 216 mm) and the striker; its Draft status and change log updated
- [ ] `lanes/mech/RECORD.md` headline updated (the track drive; how the wall grows); the cad, elec and bom follow-ups name exact figures
- [ ] `section_check.py` and `cover_check.py` pass
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Drawing (cad, T-0167); `machine.cfg` (fw, T-0169); the twin (sim, T-0163)
- The base layout itself (T-0089)
