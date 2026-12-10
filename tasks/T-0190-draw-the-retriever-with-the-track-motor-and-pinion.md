---
id: T-0190
title: Draw the retriever as ADR-0027 Amendment 1 has it: track motor, pinion and mount, overhang 107
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0189]
needs: none
outputs: [cad/retriever_envelope.py, cad/, demo/cad_positions.json, lanes/cad/findings/T-0190.md]
claimed_by: R-20261210-2334-worker-T-0190
---

## Goal

The cart carries its own track drive in the CAD, so the sweep can show it crossing a seam. Piece 3 of T-0167's decomposition.

## Context

- `docs/decisions/ADR-0027-*.md` with Amendment 1; ICD-01 sections 2, 3 and 6; `lanes/mech/findings/T-0166.md`; `lanes/cad/findings/T-0167.md` (the decomposition this task is one piece of, and the rack curb already drawn in `cad/parts/_rack.py`)
- `tasks/T-0167-*.md`: its three amendments still apply (keep-outs in the trough, the 12 mm reserve along every joint wall, the X home channel at x −117 to −111, y 153 to 177, the beam tube loop R 12.5)
- The wall stays the drawn 3 × 2 until T-0192 regroups it; the blueprint must keep building. Run `python3 demo/cad_sync.py` and the browser page tests (`npm ci --prefix demo`, `DEMO_BROWSER_REQUIRED=1 python3 -m pytest demo/tests`) before pushing
- `retriever_envelope.py` gains the 17HS15-1504S1 track motor (axis +85.85 from the mast, y as T-0189 leaves it, body z −42 to −3), the KHK SS1-20A pinion and the motor's mount off the drop bracket; overhang 107 on the cap side
- The NEMA 11 reach motor and the reach guide are T-0168's (cad, ready): if it has merged, build on it; if not, leave the reach envelope as it is and say so. Do not draw the reach twice

## Acceptance criteria

- [ ] Track motor, pinion and mount are in the manifest as real shapes (ADR-0026) and in `retriever_envelope`; the pinion meshes with `_rack.py`'s rack at the stated backlash, asserted in the part file
- [ ] `python3 cad/build.py`, `pytest cad/tests`, the demo check and the collision sweep pass (the sweep reads `retriever_envelope`); `demo/cad_sync.py --check` matches
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The reach (T-0168); the cap and tower base (T-0191)

Created by R-20261206-0922-synth (2026-12-06).

## Amendment (R-20261209-0410-synth, 2026-12-09)

- **T-0168 has merged:** the reach guide, NEMA 11, pulley, idlers and belt are drawn and the reach envelope replaced (`retriever_envelope` is 129.35 × 220.88 × 90). Build on it. The root block's plate bolts and the lift plate against the cart plate are T-0202 (cad) and T-0203 (mech).

## Amended by R-20261210-1827-synth (2026-12-10)

- T-0189 (merged) put the track motor's axis at Y_bin 203.62 in ICD-01 section 6 and `lanes/mech/section_check.py` (`S.TM_Y`). Draw the motor there. `cad/parts/_rack.py` lines 11 to 14 compute their own `AXIS_Y_FOR_BACKLASH` and the docstring still says ICD-01 has 203: read `S.TM_Y` instead and correct the docstring. `cad/parts/mast_cap.py:5` quotes a follower load of "1.98 to 3.14 N"; mech's figure is 1.94 to 3.15 N.
- T-0183 (merged) left the PETG floor patch of bin 1 over the parked track motor (RK-11) undrawn; it is a bin piece. Draw it here if it fits the session, or propose it as a child task.
