---
id: T-0167
title: Draw the wall as a starter and an add-on column: bases with rack, joint frame, piece rails, cap with striker
lane: cad
phase: F1
status: todo
priority: 1
model: opus
depends_on: [T-0166]
needs: none
outputs: [cad/, demo/cad_positions.json, lanes/cad/RECORD.md, lanes/cad/findings/T-0167.md]
claimed_by:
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
