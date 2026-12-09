---
id: T-0187
title: Draw the base joint: pins, latch, cable lane, seam saddle and contact seat, and the track rail as pieces
lane: cad
phase: F1
status: review
priority: 1
model: opus
depends_on: []
needs: none
outputs: [cad/, demo/cad_positions.json, lanes/cad/findings/T-0187.md]
claimed_by: R-20261209-0438-worker-T-0187
---

## Goal

The bin bases carry everything that joins one column to the next at floor level, so T-0192 can build the wall as a starter plus an add-on. Piece 1 of T-0167's decomposition.

## Context

- `docs/decisions/ADR-0027-*.md` with Amendment 1; ICD-01 sections 2, 3 and 6; `lanes/mech/findings/T-0166.md`; `lanes/cad/findings/T-0167.md` (the decomposition this task is one piece of, and the rack curb already drawn in `cad/parts/_rack.py`)
- `tasks/T-0167-*.md`: its three amendments still apply (keep-outs in the trough, the 12 mm reserve along every joint wall, the X home channel at x −117 to −111, y 153 to 177, the beam tube loop R 12.5)
- The wall stays the drawn 3 × 2 until T-0192 regroups it; the blueprint must keep building. Run `python3 demo/cad_sync.py` and the browser page tests (`npm ci --prefix demo`, `DEMO_BROWSER_REQUIRED=1 python3 -m pytest demo/tests`) before pushing

## Acceptance criteria

- [ ] Two tapered pins and sockets and a printed latch on the facing walls in front of the trough (the bow-tie keys go); the floor lane y 138 to 153 kept clear; the right-hand saddle's wedge rib projecting 12 mm past the face and the leaf at the right-hand seat; a seat for one Adafruit 5467 contact pair on each joint face (ICD-02 section 7)
- [ ] The track rail drawn as 543 mm and 216 mm pieces; every part in the manifest and ≤ 250 mm printed
- [ ] `python3 cad/build.py`, `pytest cad/tests`, the demo check and the collision sweep pass; `demo/cad_sync.py --check` matches
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Joint frame, lids, covers and top rail (T-0188); the retriever (T-0190); the cap and tower base (T-0191); regrouping the assembly (T-0192)

Created by R-20261206-0922-synth (2026-12-06).

## Amendment (R-20261209-0410-synth, 2026-12-09)

- **A dead run left work on `origin/task/T-0187` as it stood on 2026-12-06** (pull request #207, closed as stale: commit 91681aa, +245/−57 in `cad/assembly.py`, `cad/parts/bin_shell.py`, `cad/parts/bin_key.py`, two tests; its cad build was red). A newer run (#212) holds the task as this is written. **T-0168 has since merged into the same files** (`cad/assembly.py`, the cap's rail socket ledge trimmed from x 670): merge `main` first.
