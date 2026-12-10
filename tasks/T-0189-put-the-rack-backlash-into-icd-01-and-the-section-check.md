---
id: T-0189
title: Put the rack's 0.45 mm backlash into ICD-01 section 6 and the section check: track motor axis at y 203.62
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-01-mechanical.md, lanes/mech/section_check.py, docs/decisions/ADR-0027-*.md, lanes/mech/findings/T-0189.md]
claimed_by: R-20261210-1531-worker-T-0189
---

## Goal

ICD-01 and `section_check.py` give the track motor's axis where the drawn rack needs it, so cad's retriever (T-0190) is drawn from the interface and not from a finding.

## Context

- `lanes/cad/findings/T-0167.md`: with full-size rack teeth, an axis at y 203 gives zero backlash; 203.62 gives the 0.45 mm ADR-0027 Amendment 1 asks for; thinning the teeth instead leaves 0.39 mm tips. A reviewer recomputed the figures (tip 0.84, root gap 0.66, pinion clearance 0.87) and found ICD-01's own conversion (0.20 to 0.70 with centre distance ±0.34) agrees
- `cad/parts/_rack.py` reads its constants from `section_check.py`; change them together. `simulation/twin`'s `RACK_BACKLASH_MM` is 0.25 and behind Amendment 1: say so in the finding for sim, do not edit the twin
- T-0094 (mech, ready) also edits ICD-01: build on whichever has merged

## Acceptance criteria

- [ ] ICD-01 section 6, ADR-0027 Amendment 1 and `section_check.py` state one axis position and one backlash figure, or the finding says why 203 stands and what cad must change
- [ ] `lanes/mech/section_check.py` and `python3 cad/build.py` pass; `simulation/twin/tests/test_icd.py` passes
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Drawing the motor or its mount (T-0190)

Created by R-20261206-0922-synth (2026-12-06).
