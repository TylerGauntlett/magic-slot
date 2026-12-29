---
id: T-0486
title: Hold the track motor's radial load at a jam against what its sheet allows, and say what happens if it is over
lane: mech
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [lanes/mech/section_check.py, lanes/mech/findings/T-0486.md]
claimed_by: R-20261229-0122-worker-T-0486
---

## Goal

A row of `lanes/mech/section_check.py` holds the radial load on the track motor's shaft against the motor's own sheet. T-0372 read that
the sheet of the track motor (S-047) allows 21 N at 20 mm of shaft, and that the pinion pushes 24 N when the cart jams at run current;
service needs 5.8 N. No row checks it, and the motor is a part the one order buys.

## Context

- `lanes/mech/findings/T-0372.md`: the paragraph on the motors' sheets (the 21 N, the 24 N and the 5.8 N) and "Proposed next tasks"
- `lanes/mech/section_check.py`: block "T-0372", and the row for the lift shaft's 11.7 N against 10 N (C-1755) as the pattern
- ADR-0027 section 4 (the track drive: pinion, rack, run and hold current); ICD-02 section 2 (one current per motor)
- `release/bom/bom.csv` row S-047

## Acceptance criteria

- [ ] The row computes the radial load at a jam from the run current the firmware's pin file sets and from the pinion as drawn, not from a second copy of the numbers, and compares it with the sheet's limit at the distance along the shaft where the pinion really sits. Every figure carries its evidence tag; the sheet's figure is read from the stored sheet or looked up, not recalled.
- [ ] The finding says which it is: within the limit where the pinion sits; over it but only in a jam that the service ends within a stated time, and accepted with its reason; or over it in a way that needs a change (the pinion nearer the motor's face, a lower run current, an outboard bearing). A change that alters a drawn part or a current is written as a proposed task for its lane, not made here.
- [ ] If the row is accepted over the limit, B-002's page or T-0481's first-build page gets its line by a routed inbox line to qa (C-2118 applies: the pull request that moves `section_check.py` edits B-002's page and `thresholds.md` itself where a mark changes).
- [ ] `cad.yml` passes with the new row.
- [ ] Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The reach and lift motors (held by T-0372's block).
- Changing the track's run current (fw, elec) or the pinion's place (cad).

Created by R-20261227-1757-synthesizer (2026-12-27) from the review note of T-0372 (#650) and mech's (proposed) inbox line.
