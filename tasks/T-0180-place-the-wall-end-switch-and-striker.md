---
id: T-0180
title: Place the wall-end switch and the cap's striker, and settle three figures two mech decisions state differently
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/mech/section_check.py, docs/interfaces/ICD-01-mechanical.md, docs/decisions/ADR-0027-wall-grows-by-columns.md, docs/decisions/ADR-0016-bin-module-mechanics.md, lanes/mech/RECORD.md, lanes/mech/findings/T-0180.md]
claimed_by: R-20261210-0656-worker-T-0180
---

## Goal

T-0166 found the riding track motor a place but gave the wall-end switch and the striker no position or envelope, only a 5 mm gap. T-0164 and T-0166 were written side by side and state three things differently. Close both before cad draws the starter (T-0167 may run in parallel; give it exact figures).

## Context

- `lanes/mech/findings/T-0166.md`, `lanes/mech/findings/T-0164.md`; ICD-01 section 6; reviews in `sync/runs/R-20261206-0334-synth.md`
- A place exists (reviewer): the lane y 153 to 181.85, between the loop arm and the track motor, is free beyond the cap face +4.5; a tab on the cap base in the rail's line with the switch at the cart plate's right edge. The switch cannot go on the motor's far face (2 mm to the cap wall)
- The cap is 82.00 mm for 82.00 needed, and the motor stops 2 mm from the cap wall after 1 mm of over-travel: state the stopping distance `MEASURE_WALL` must keep (fw, T-0169) and whether the cap should be 84 mm
- Give rule: T-0164 rules the repeatable part of the cup-height give may use all of TH-H2 and only the scatter must stay under half; T-0166's joint-frame checks hold the whole give to half (12.8 and 13.9 µm against 15)
- Follower load: 1.98 to 3.14 N (T-0164) leaves out the 0.28 kg track motor riding the cart at y 203 (about +0.5 N); ADR-0027 line 148 still says 1.7 to 2.65 N
- Overhang toward the cap: ADR-0016 Amendment 3 C5 says 62.7 mm, ICD-01 says it grows from 76.8 to 107.0; `lanes/mech/RECORD.md` line 144 and ICD-01 line 102 say 273 mm tall where 275 is drawn; Amendment 2's 0.016 mm is for one 800 mm rail, which ADR-0027 replaces

## Acceptance criteria

- [ ] Switch and striker have positions and envelopes in `section_check.py` (checks that can fail) and in ICD-01 section 6, at 2, 3 and 4 columns
- [ ] One give rule in both sets of checks; the follower load restated with the track motor; ADR-0027 line 148 follows
- [ ] The stopping distance for `MEASURE_WALL` stated; the cap width confirmed or changed (a width change is a headline figure: say so at the top of the report)
- [ ] The overhang and the 275 mm height stated once and the same in ADR-0016, ICD-01 and the report
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself)

## Out of scope

- Drawing anything (T-0167)
- The base layout (T-0089)

Created by R-20261206-0334-synth (2026-12-06).
