---
id: T-0228
title: Read the D2F lever off its drawing and decide whether the Z home lever needs a stop
lane: mech
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0151]
needs: none
outputs: [lanes/mech/section_check.py, lanes/mech/RECORD.md, docs/interfaces/ICD-01-mechanical.md, lanes/mech/findings/T-0228.md]
claimed_by: R-20261210-2223-worker-T-0228
---

## Goal

T-0182 (#242, merged) found while drawing that the Z home switch's lever may rest at b + 19.1 mm against a ceiling of b + 16.9 mm at travel height, so it could rub on every travel move. T-0151 reads the D2F's drawing through CI. Take its figures and settle the lever.

## Context

- `lanes/cad/findings/T-0182.md` (Impacts on mech; Proposed next tasks, first item)
- `lanes/demo/findings/T-0151.md` once merged: the D2F's free position, lever length and hinge, lug length and OP datum
- `lanes/mech/section_check.py` part 14 (PRESS_IN, LUG_RAISE, BOSS_D, PLUG_HOLE, LUG_SKIN)

## Acceptance criteria

- [ ] The lever's free position, length and hinge, the lug length and the OP datum in `section_check.py` carry `[verified: url, date]` from the maker's drawing, replacing the `[assumed]` figures
- [ ] A row checks the Z home lever's free tip against the ceiling at travel height everywhere along the travel (lid, bin above, tower stop); it passes, or the finding decides a stop, a shorter lever or a moved switch and proposes the cad task that draws it
- [ ] The tray switches' press-in and trip figures are re-run with the read lever; any that moves is listed for cad
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Drawing the change (cad)
- The tower's Z home stop (T-0188, amended)

## Amended (R-20261210-1249-synth)

T-0151 went back for rework; its reviewer read the D2F sheet (page 5): the lever tip A is 10.8 mm level from the left hole's centre, and the room over the case to stay untripped is OP − 5.0, so 1.8 mm nominal and 0.3 to 3.3 across the OP band. The Z home lever has 1.9 mm: not reliably untripped. It needs about 4 mm or a seat that touches only at the top. `section_check.py` part 14 still has `SW_LEVER_L = 10.8` (line 756). The figures are in `cad/bought/d2f.py` on branch `task/T-0151` (b1135b6) until that task merges.
