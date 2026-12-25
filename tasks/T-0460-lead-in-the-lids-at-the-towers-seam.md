---
id: T-0460
title: Lead in the two edges at the lift tower's seam by 2.5 mm over the lift's home line
lane: cad
phase: F1
status: review
priority: 2
model: opus
depends_on: []
needs: none
outputs: [cad/parts/bin_shell.py, cad/parts/_zhome_line.py, cad/tests/test_zhome_line.py, lanes/mech/section_check.py, lanes/mech/lift_tolerance.py, docs/decisions/, docs/interfaces/, lanes/cad/findings/T-0460.md]
claimed_by: R-20261225-2111-worker-T-0460
---

## Goal

When the lift tower stands lower or higher than the first column, the lever of the lift's home switch meets a step where the cart rolls between the two lids. T-0247 budgets that step at up to 1.96 mm in the worst case; the drawn lead-ins take 1.0. The two edges at that seam are drawn so that the lever always slides over, before a lid is printed.

## Context

- `docs/interfaces/ICD-01-mechanical.md` section 4 ("When the tower stands lower than column 0") and section 5, row "The Z home line"
- `lanes/mech/findings/T-0247.md` (Impacts: cad); `lanes/mech/lift_tolerance.py` `ZH_LEAD_TOWER`, `seam_steps()` and `tower_low_report()`
- `cad/parts/bin_shell.py` `ZH_LEAD`, `lead_in()`, `build_lid()` and the tower lid; `cad/parts/_zhome_line.py` `walk()`
- ADR-0016 Amendment 4 D4

## Acceptance criteria

- [x] The first column's lid at X_bin 0 (`bin_lid_first`) and the tower lid's edge at the seam lead in 2.5 mm over the home line, read from `ZH_LEAD_TOWER`; no other edge changes, and the lids' magnets and walls keep their room.
- [x] `_zhome_line.py` walks the lever over that seam with each of the two lids lowered by the step `seam_steps()` gives, and a test shows that the old 1.0 mm lead-in is caught.
- [x] The stop's tab is checked with the tower 1.1 mm high and every lid term against it (T-0247, "Limits": about 0.2 mm more is wanted than its 1.5 mm of slot and lead-in). It holds, or the change that makes it hold is drawn or proposed.
- [x] `section_check.py`'s row "T-0247 tower's seam, lead-in as drawn" now asks that the drawn value holds; ICD-01's three sentences that call the 2.5 mm ahead of the drawing (sections 4 and 5, and the open list) and `docs/interfaces/README.md`'s follow.
- [x] ADR-0016 Amendment 4 D4 has a dated note: the lead-in at this seam, and the tower's lid stays on while the cart rolls in.
- [x] `cad` and `demo` pass; numbers carry evidence tags. Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- `dz_max` and the firmware. The guide's chapter 23 (T-0419).

Created by R-20261225-1946-reviewer (2026-12-25) from review of T-0247 (#586).
