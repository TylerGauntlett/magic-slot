---
id: T-0240
title: Bring the electrical interface in line with the photo station's lights and close what review left in T-0179
lane: elec
phase: F1
status: todo
priority: 3
model: opus
depends_on: []
needs: none
outputs: [docs/interfaces/ICD-02-electrical.md, docs/decisions/, lanes/elec/, lanes/elec/findings/T-0240.md]
claimed_by:
---

## Goal

T-0208 (merged) set the station's lights at two 75 mm strips, 1.2 W and 0.24 A; the electrical interface still carries 1.6 W and 0.32 A. Review of T-0179 left four small points.

## Context

- `lanes/vision/findings/T-0208.md` (Impacts on elec), `lanes/vision/station_geometry.py`; `docs/interfaces/ICD-02-electrical.md` line 39 and W09 (line 234)
- `sync/runs/R-20261210-1539-synth.md` (review of T-0179): `ICD-02:113` says the track motor's connector is "on the body's top end, toward the arm" where the finding and ADR-0005 Amendment 3 say front face; `ICD-02:174` "X 32.5 to 52.5" against `cable_runs.py`'s 32; `ADR-0005:111` still budgets motors at 1.0 A and 1.6 Ω; the 17HS15-1504S1's figures are tagged verified from the -X1 sibling's table because the S1's page refused the read
- ADR-0013 Amendment 1 line 182 gives the field as 146.6 × 84.1 mm; 30.7 px/mm with square pixels gives 150.0 × 84.4 (vision corrects ICD-06 in T-0237)
- T-0194 edits ICD-02 too: if it is in an open pull request, keep to the lines named here

## Acceptance criteria

- [ ] ICD-02's light power and W09's current follow the strips as specified, and the 5 V or 24 V budget is re-added with the new figure
- [ ] The four review points are closed (the S1's own datasheet read through CI if the page still refuses a session; otherwise the tag says which part's table it is)
- [ ] ADR-0013 Amendment 1's field figure is corrected by a dated note, or the finding says why 146.6 × 84.1 stands
- [ ] `lanes/elec/scripts/cable_runs.py`, `simulation/klipper/check_pins.py` and `python3 lanes/mech/base_layout.py` pass; ICD-02's change log has a line
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The nine open wiring points (T-0194)
- `hold_current` in the pin file (fw, T-0201)

Created by R-20261210-1539-synth (2026-12-10).

## Amended by R-20261210-1827-synth (2026-12-10)

- From review of T-0194 (merged), same documents: `docs/decisions/ADR-0005-controller-and-power.md` line 212 still says `^!PA1` (ICD-02 section 2 now reads the wall-end switch as `^PA1`, normally closed); ICD-02 section 8's intro (about line 248) still says joins sit "at a fixed end", against ADR-0019's new rule that a join may sit clamped on a moving body past the chain's clamp. T-0194 left pointers ("1.2 W: T-0240") on ICD-02 rows 44 and 279: replace them with the figures.
