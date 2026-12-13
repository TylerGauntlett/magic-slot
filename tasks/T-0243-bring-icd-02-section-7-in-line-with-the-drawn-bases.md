---
id: T-0243
title: Bring the electrical interface's section 7 in line with the bases as drawn, and the elec report's soldering decision with ADR-0019
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, docs/decisions/, lanes/elec/, lanes/elec/findings/T-0243.md]
claimed_by: R-20261213-0739-worker-T-0243
---

## Goal

T-0183 (merged) drew what stands in the bases; ICD-02 section 7 still describes them as laid out on paper. T-0194 (merged) made soldering a bench step of about 64 joints; the elec report's decision 3 still says none.

## Context

- `lanes/cad/findings/T-0183.md` (Impacts on elec): the board's orientation (POWER end to the jack, terminals to the front) on one printed PETG tray, wire notches at y 30 to 40, the X home wire in a 3 × 2 mm floor groove, the camera cable's slot in `bin_shell_cam`, the regulator laid flat at x 50 to 140, the pump on rubber feet in collars, the fuse cradle and lever-connector combs
- `cad/parts/bin_shell.py` lines 897 to 1075 and `cad/tests/test_base_fit.py` are the drawn positions; ADR-0021: a part's position is stated once, in cad's manifest, so ICD-02 should point at it and not copy figures
- `lanes/elec/findings/T-0194.md`; `lanes/elec/RECORD.md` decision 3 (line 170) and line 208 contradict the Summary T-0194 corrected
- Review of T-0194 left: `ADR-0019` line 334 "the fuse and holder cost about $2" has no tag; "0287004" is a series stem, not an orderable part number (the register's unpriced line says 0287004.U); the Core Electronics link ends `.html.plain.md`; several "stored copy" reads carry no copy date
- T-0240 edits ICD-02 too (the station lights, and now section 8's intro and ADR-0005 line 212): keep to section 7 and the lines named here if it is in an open pull request

## Acceptance criteria

- [ ] ICD-02 section 7 describes the bases as drawn, or points at cad's manifest for each position; `python3 lanes/mech/base_layout.py`, `lanes/elec/scripts/cable_runs.py` and `simulation/klipper/check_pins.py` pass; cable lengths in sections 4 and 8 are regenerated if a run moved
- [ ] `lanes/elec/RECORD.md` decision 3, its "would need re-review" line and its alternatives row say what ADR-0019 now says (solder at the bench only, the joint count, lever connectors elsewhere), with a note at the top saying the headline changed and why
- [ ] The four review points on ADR-0019 are closed
- [ ] ICD-02's change log has a line; every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The station's lights and section 8's intro (T-0240)
- Switch polarity in the firmware (fw, T-0244)
- Parts register rows (bom, T-0204)

Created by R-20261210-1827-synth (2026-12-10).
