---
id: T-0159
title: Read the control board's mounting holes through CI and correct the two elec scripts
lane: elec
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [lanes/elec/scripts/, lanes/elec/findings/T-0159.md, .github/workflows/elec-board.yml, lanes/elec/RECORD.md]
claimed_by: R-20261206-0951-worker
---

## Goal

T-0052 and T-0142 merged partly met, with the ladder worked honestly: the board's mounting-hole pattern, the output ratings of the exact V3.0 revision, and the Pi's socket positions stayed unread, and review confirmed defects in both scripts the findings cite as their derivation.

## Context

- `lanes/elec/findings/T-0052.md`, `lanes/elec/findings/T-0142.md`; `sync/runs/R-20261205-1809-synth.md` (reviews of #147, #144)
- `.github/workflows/elec-board.yml`, `.github/workflows/elec-pages.yml` (rung 2 of the ladder)

## Acceptance criteria

- [ ] The board's SIZE drawing is rendered or parsed in CI and the hole positions read; the two r 1.55 mm cylinders at X 49.85 and 89.85, Y 50.67 in the STEP output (40 mm apart, unexplained in the finding) are identified as holes or not
- [ ] The 8 A, 10 A, 1 A and "under 15 A" figures are reproducible: the workflow reads the manual they come from again (today they survive only in the annotations of run 145744023238) and the clone is pinned to a commit; the WSF3085 and PL4009 datasheets are read if reachable
- [ ] `lanes/elec/scripts/lift_current.py:43`: the search no longer includes `vsense` = 0 codes Klipper never picks at low current (`tmc2130.py:150-160`); the finding's table is restated (reviewer: 0.337 A at efficiency 0.3; 15.5 N is over T-0126's 15 N line, not "right at" it); the force at the lowest settable 0.031 A is stated
- [ ] `lanes/elec/scripts/pi_reach.py:32`: `DSI_LENGTHS` includes 457 and the X >= 30 limit is stated in the script and in ICD-02; the "any quarter turn" wording in the T-0142 finding becomes "at least one"
- [ ] The Pi 4's socket positions come from its mechanical drawing (through CI if needed), replacing `[assumed]` ones; if demo's T-0111 already reads that drawing, use its result
- [ ] `lanes/elec/RECORD.md` lines near 25, 78, 160 and 238 no longer say the board's limits are unread
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls; every number tagged

## Out of scope

- Pump and valve current (bench, B-002); evening out the station light (proposed)
