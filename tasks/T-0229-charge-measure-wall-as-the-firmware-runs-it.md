---
id: T-0229
title: Charge MEASURE_WALL as the firmware runs it, model the cover loop in the twin, and add and remove a column end to end
lane: sim
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0224]
needs: none
outputs: [simulation/twin/, simulation/e2e/, lanes/sim/findings/T-0229.md]
claimed_by: R-20261211-0825-worker-T-0229
---

## Goal

After T-0169 and T-0170 the firmware and the service count the wall and react to the cover loop, but the twin charges the count as one run and has no cover loop, and no scenario changes the wall mid-collection.

## Context

- `lanes/fw/findings/T-0169.md` (Impacts on sim: 13 / 20 / 26 s in the twin against 12 / 27 / 42 s in the firmware)
- `lanes/app/findings/T-0170.md` (Impacts on sim; `STATE_MACHINE.md` section 11)
- `lanes/sim/findings/T-0177.md` (`World` at 2, 3 and 4 columns)

## Acceptance criteria

- [ ] The twin's clock charges `MEASURE_WALL` as the macro runs it (runs between windows, 0.5 mm steps, the buffer each); twin and Klipper replay agree within a stated tolerance at 2, 3 and 4 columns
- [ ] The twin models the cover loop: opening it gives `E_COVER_OPEN` to a new move, lets a running move finish and leaves the machine not homed, as ICD-03 says
- [ ] `catalog.new_db` writes `pocket.column_no`; ICD-05 3.2's nullable column is proposed to app for tightening
- [ ] Two end-to-end scenarios at four columns: a column added mid-collection, and a middle column taken off and put back; every filed card is still found
- [ ] `COVERAGE.md` regenerated; `sim e2e` passes
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- One-sided arrival (T-0224)
- The service's calibration job (T-0226)
