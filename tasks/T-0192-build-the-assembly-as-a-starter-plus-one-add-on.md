---
id: T-0192
title: Build the assembly as a starter plus one add-on column, sweep the seam crossings, and update the cad report's headline
lane: cad
phase: F1
status: claimed
priority: 1
model: fable
depends_on: [T-0187, T-0190, T-0191, T-0251, T-0252]
needs: none
outputs: [cad/assembly.py, cad/, demo/cad_positions.json, lanes/cad/RECORD.md, lanes/cad/findings/T-0192.md]
claimed_by: R-20261214-1436-worker-T-0192
---

## Goal

The blueprint shows a 2 × 2 starter with one 1 × 2 column joined to it instead of one 3 × 2 machine (Tyler's O-5). Piece 5, the last, of T-0167's decomposition; T-0171, T-0172 and T-0183 wait on it.

## Context

- `docs/decisions/ADR-0027-*.md` with Amendment 1; ICD-01 sections 2, 3 and 6; `lanes/mech/findings/T-0166.md`; `lanes/cad/findings/T-0167.md` (the decomposition this task is one piece of, and the rack curb already drawn in `cad/parts/_rack.py`)
- `tasks/T-0167-*.md`: its three amendments still apply (keep-outs in the trough, the 12 mm reserve along every joint wall, the X home channel at x −117 to −111, y 153 to 177, the beam tube loop R 12.5)
- The wall stays the drawn 3 × 2 until T-0192 regroups it; the blueprint must keep building. Run `python3 demo/cad_sync.py` and the browser page tests (`npm ci --prefix demo`, `DEMO_BROWSER_REQUIRED=1 python3 -m pytest demo/tests`) before pushing

## Acceptance criteria

- [ ] `cad/assembly.py` builds the MVP as starter plus one add-on from the pieces of T-0187, T-0188, T-0190 and T-0191; interference, pocket and completeness checks pass; `pytest cad/tests` passes
- [ ] The collision sweep shows zero interferences; the roller crosses the top-rail joint and the cart crosses the track-rail joint in the sweep
- [ ] `demo/cad_sync.py --check` matches; the demo check and the browser page tests pass; the cad report's headline (how the wall grows) is updated in `lanes/cad/RECORD.md`
- [ ] Every acceptance criterion of T-0167 is met on `main` after this merges, or the finding names what is not and why
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- The demo's story of a column joining (T-0171); coupons for the joint bench test

Created by R-20261206-0922-synth (2026-12-06).

## Amended by R-20261210-2348-synth (2026-12-11)

- T-0188 merged with the lid decision only; its drawing is T-0251 (joint frame, lids and back covers) and T-0252 (top rail in pieces, cap sockets). `depends_on` now names them instead of T-0188.
