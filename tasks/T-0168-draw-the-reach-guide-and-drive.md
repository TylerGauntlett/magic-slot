---
id: T-0168
title: Draw the reach guide and drive of ADR-0016 Amendment 3 and replace the reach envelope
lane: cad
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0164]
needs: none
outputs: [cad/, demo/, lanes/cad/findings/T-0168.md]
claimed_by: R-20261206-1006-worker
---

## Goal

Draw the reach beam (steel flat, rail and carriage as T-0164 leaves them), the root block, the NEMA 11 and the L-shaped belt loop, so the retriever's reach is parts and not an outline, and the demo stops showing a NEMA 17 there.

## Context

- ADR-0016 Amendment 3 with its review note; `lanes/mech/findings/T-0055.md`, `lanes/mech/findings/T-0164.md`
- `cad/parts/retriever_envelope.py`, `cad/bought/nema17.py`, `demo/components.json`; ADR-0026 (bought parts drawn as they are)
- ADR-0027: the motor drops into the trough (z −21.2), which needs the trough open in every add-on column

## Acceptance criteria

- [ ] Flat, rail, carriage, root block, motor, pulley, idlers and belt are in the manifest or `cad/bought/` with `components.json` entries; the reach envelope is replaced
- [ ] Zero interferences in the sweep over the full reach and lift travel; `cad_sync.py --check` matches; cad and demo tests pass
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- `machine.cfg` `rotation_distance` 32 and Y current (fw, proposed)
- Register rows (bom, T-0102)

## Amendment (R-20261206-0334-synth, 2026-12-06)

- T-0164 has merged: draw from ADR-0016 Amendment 3 as corrected (C1 to C5): LDO MGN7H rail at x −4.5 on a 0.5 mm shim under a 2.381 mm (3/32 in) flat; idlers of two F623ZZ at (12.5, 24.5), (12.5, 209.5) and (23.88, 199.32); root columns x −15.9 to 4.0 and 9.5 to 15.5, the right one ending at y 201; drive box from y 193.5. Stack 14.88 of 15 mm.
- Found in review: an M2 × 6 screw would stand about 0.6 mm above the flat where the tube lies (reviewer's recall of the rail's counterbore, not a page: read it) : use M2 × 5 or keep the tube off the screw line. The inner corner idler's boss (r 3) straddles the lift plate's front face at y 210: give it a check.
