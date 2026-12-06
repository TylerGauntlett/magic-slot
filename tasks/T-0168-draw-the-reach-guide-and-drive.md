---
id: T-0168
title: Draw the reach guide and drive of ADR-0016 Amendment 3 and replace the reach envelope
lane: cad
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0164]
needs: none
outputs: [cad/, demo/, lanes/cad/findings/T-0168.md]
claimed_by:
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
