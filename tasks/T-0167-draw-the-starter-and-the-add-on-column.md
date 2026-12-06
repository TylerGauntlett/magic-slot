---
id: T-0167
title: Draw the wall as a starter and an add-on column: bases with rack, joint frame, piece rails, cap with striker
lane: cad
phase: F1
status: done
priority: 1
model: opus
depends_on: [T-0166]
needs: none
outputs: [cad/, demo/cad_positions.json, lanes/cad/RECORD.md, lanes/cad/findings/T-0167.md]
claimed_by: R-20261206-0503-worker
---

## Goal

Draw ADR-0027 as mech's T-0166 dimensions it, so the blueprint shows a 2 × 2 starter with one 1 × 2 column joined to it instead of one 3 × 2 machine.

## Context

- `docs/decisions/ADR-0027-*.md`; `lanes/mech/findings/T-0166.md`; `lanes/cad/findings/T-0147.md` (the sockets, end saddles, mast cap and 800 mm rails just drawn: the mast cap, roller and 236 mm column should survive; sockets, stops and saddles move into each column)
- `cad/assembly.py`, `cad/parts/bin_shell.py`, `cad/manifest.lock.json`; run `python3 demo/cad_sync.py` before pushing
- If this is more than one session, the output is a decomposition (base and rack; joint frame, lids and covers; cap and tower base; assembly) and the first piece

## Acceptance criteria

- [ ] Base with rack curb, pins, latch, cable lane and seam saddle with wedge rib and leaf; joint frame; 196 mm lids and back covers; cap with striker and without sockets; tower base without the track motor seat; rails as 543 mm and 216 mm pieces: all in the manifest, each ≤ 250 mm
- [ ] `cad/assembly.py` builds the MVP as starter plus one add-on; interference, pocket and completeness checks pass; `pytest cad/tests` passes
- [ ] The collision sweep shows zero interferences; the roller crosses the top-rail joint and the cart crosses the track-rail joint in the sweep
- [ ] `demo/cad_sync.py --check` matches; the demo check passes; the cad report's headline (decision on how the wall grows) is updated
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The demo's story of a column joining (T-0171)
- Coupons for the joint bench test (proposed, after this)

## Amendment (R-20261206-0334-synth, 2026-12-06)

- **T-0166 has merged: draw from ADR-0027 Amendment 1 and ICD-01 section 6, not from the ADR's first motor placement.** End cap 82 mm with a 22-tooth rack stub (68.9 mm) and the striker; rack curb y 180 to 194, z −67 to −54, 69 teeth per 216 mm; no rack in the tower base; the track motor (17HS15-1504S1, 39 mm) on a mount off the drop bracket, axis +85.85 from the mast, y 203, body z −42 to −3; joint frame 249 × 205 × 20 with a 20 × 6 post at y 241 to 247; widths 634 / 850 / 1,066 mm. `retriever_envelope.py` needs the track motor, the NEMA 11 and overhang 107 on the cap side; `bin_shell.py`'s cap reads `P.ENCLOSURE_ENDCAP_MM` (still 50).
- The wall-end switch and striker have no place yet: T-0180 (mech) gives one; if it has not merged, draw the reviewer's proposal (see T-0180's context) and say so.
- **Lid thickness is yours to pick** from the table in ADR-0018 Amendment 1 (T-0153): 5 mm carries 2 kg, 7 mm about 5 kg for 2 mm more height. `lanes/mech/cover_check.py` asserts `LID_T == 5.0`, lid 325 to 340 g and height 275, and `cad/tests/test_covers.py` asserts the load under 2.5 kg: a change edits ADR-0018 and both in the same pull request. Record the choice as a judgment call.
- Trough keep-out: nothing fixed behind y 128 above z −64 except rail, saddles, curb and the loop lane; the loop's moving lane (y 138 to 153) touches the saddles at y 153 with no clearance: mind the chain's outside width. A seat for one Adafruit 5467 contact pair on each joint face and the jack in the tower base's left end wall (ICD-02 section 7, T-0071).

## Amendment (R-20261206-0448-synth, 2026-12-06)

**T-0165 and T-0089 merged.** The tray lip, magnet seats and hidden switch are T-0182; what stands in the bases is T-0183, which waits on this task. Leave room for both: a 12 mm reserve along every joint wall, the deck at y 85 to 128 (top z -47), and the tower base's rail end stop at x -117 to -111, y 153 to 177 where the X home channel must pass (`lanes/mech/findings/T-0089.md`). The beam tube loop is R 12.5 (`lanes/mech/findings/T-0165.md`).

## Amendment (R-20261206-0922-synth, 2026-12-06)

**Merged as a decomposition plus the first piece (rack curb in every bin base, `cad/parts/_rack.py`).** The rest: T-0187 (base joint, track rail pieces), T-0188 (joint frame, lids, covers, top rail pieces, lid thickness), T-0189 (mech: backlash into ICD-01), T-0190 (retriever with track motor), T-0191 (end cap, tower base), T-0192 (assembly as starter plus add-on, sweep, report headline). T-0171, T-0172 now wait on T-0192 and T-0183 on T-0187.
