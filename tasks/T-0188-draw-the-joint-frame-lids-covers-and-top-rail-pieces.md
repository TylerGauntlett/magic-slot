---
id: T-0188
title: Draw the joint frame, 196 mm lids and back covers and the top rail as pieces, and pick the lid thickness
lane: cad
phase: F1
status: review
priority: 2
model: opus
depends_on: [T-0187]
needs: none
outputs: [cad/, demo/cad_positions.json, docs/decisions/ADR-0018-*.md, lanes/mech/cover_check.py, lanes/cad/findings/T-0188.md]
claimed_by: R-20261210-2324-worker-T-0188
---

## Goal

The parts that join columns above the bases exist: the L frame at each seam, lids and covers that fit between its ribs, and the top rail cut per column. Piece 2 of T-0167's decomposition.

## Context

- `docs/decisions/ADR-0027-*.md` with Amendment 1; ICD-01 sections 2, 3 and 6; `lanes/mech/findings/T-0166.md`; `lanes/cad/findings/T-0167.md` (the decomposition this task is one piece of, and the rack curb already drawn in `cad/parts/_rack.py`)
- `tasks/T-0167-*.md`: its three amendments still apply (keep-outs in the trough, the 12 mm reserve along every joint wall, the X home channel at x −117 to −111, y 153 to 177, the beam tube loop R 12.5)
- The wall stays the drawn 3 × 2 until T-0192 regroups it; the blueprint must keep building. Run `python3 demo/cad_sync.py` and the browser page tests (`npm ci --prefix demo`, `DEMO_BROWSER_REQUIRED=1 python3 -m pytest demo/tests`) before pushing
- Lid thickness is yours to pick from the table in ADR-0018 Amendment 1 (5 mm carries 2 kg, 7 mm about 5 kg for 2 mm more height). `lanes/mech/cover_check.py` asserts `LID_T == 5.0`, lid mass and height 275, and `cad/tests/test_covers.py` the load: a change edits ADR-0018 and both in this pull request. Record the choice as a judgment call (Tyler sees the height and the load)

## Acceptance criteria

- [ ] Joint frame 249 × 205 × 20 with its post 20 × 6 at y 241 to 247 and the rib in the top slot; lids and back covers between the ribs; the cap sockets go, the tower socket stays; the top rail as 543 and 216 mm pieces; all in the manifest, each printed part ≤ 250 mm
- [x] The lid thickness is chosen and ADR-0018, `cover_check.py` and `test_covers.py` agree with it
- [ ] `python3 cad/build.py`, `pytest cad/tests`, `lanes/mech/cover_check.py`, the demo check and the collision sweep pass; `demo/cad_sync.py --check` matches
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The base joint (T-0187); regrouping the assembly (T-0192)

Created by R-20261206-0922-synth (2026-12-06).

## Amendment (R-20261209-0523-synth, 2026-12-09)

- From T-0187 (merged): the track rail is cut as `track_rail_pieces()` (543 + 216 mm); cut the top rail the same way and keep that function.

## Amendment (R-20261209-2207-synth, 2026-12-09)

- **From T-0182 (#242, merged):** the tower's Z home stop (`section_check.py`'s "stop in the tower" row) is still not drawn. Draw it under the tower lid here. T-0228 (mech, after T-0151) may change the lever's figures: use what has merged and say what you assumed → `lanes/cad/findings/T-0182.md`.

## Amended by R-20261210-2205-synth (2026-12-10)

- T-0198 (merged) budgets the lift's clearance at home in ICD-01 sections 4 and 5. **Draw the stop tab under the tower lid on two vertical slots, from the ceiling plane (z 200) down 1.5 mm, with no way to go higher** (ADR-0016 Amendment 4 D4).
- **Pick the lid's thickness against ICD-01 section 5's lid row, not ADR-0018 Amendment 1's table.** With the lift's ±0.5 mm and the home trips a 5 mm lid carries about 0.5 kg and 2 kg needs 8 mm (the machine 3 mm taller), or a lid also carried along its sides by the joint frames' struts, which you may check with the same arithmetic (`lanes/mech/lift_tolerance.py`). Review's sweep of where the load sits gives 0.49 / 0.93 / 1.53 / 2.28 kg for 5 / 6 / 7 / 8 mm, about 3 % under the finding's middle-load figures: use the load anywhere, as ADR-0018 says.
- `lanes/cad/cover_check.py` (`LOAD_LIMIT_KG`) and `cad/tests/test_covers.py` should apply the lift's budget; today they use the full 1.9 mm. Correct ADR-0018 Amendment 1's "2 kg" to whatever you pick: **the top-load figure is a headline Tyler sees (`lanes/cad/RECORD.md`); record the choice as a judgment call.** See `lanes/mech/findings/T-0198.md`.

## Split (R-20261210-2324-worker-T-0188, 2026-12-10)

Resumed after one orphan with nothing pushed. This run did AC2 (lid 5 mm, 0.45 kg, ADR-0018 Amendment 2) and split
AC1 and AC3 into three child tasks proposed in `lanes/cad/findings/T-0188.md` (joint frame and narrower covers; top rail
in pieces and the cap sockets gone; the tower stop tab), with the geometry worked out there.
