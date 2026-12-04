---
id: T-0092
title: Move the service to the enclosed layout, drive the photo station, then make it the twin's default
lane: app
phase: F1
status: todo
priority: 1
depends_on: [T-0091]
needs: none
outputs: [software/service/, simulation/twin/params.py, lanes/app/findings/T-0092.md]
claimed_by:
---

## Goal

The pick-and-place state machine is tested against the open wall, a machine the project no longer builds. On the enclosed layout the camera reads nothing unless the head is at the photo station with the lights on. Move the service and its tests to the enclosed layout, send the station and lights commands, and flip the twin's default so there is one machine.

## Context

- `lanes/sim/findings/T-0063.md` (new twin calls: `goto_station`, `lights`, `tray_seated`, `power_loss`, the `blocked` fault)
- `software/service/pickplace.py`, `software/service/STATE_MACHINE.md`
- `docs/interfaces/ICD-03-motion.md`, `docs/interfaces/ICD-05-catalog.md`
- `lanes/app/LANE.md`, `lanes/app/INBOX.md`

## Acceptance criteria

- [ ] `test_pickplace.py` and the rest of the service suite run on the enclosed layout and pass
- [ ] Intake goes to the station and switches the lights on before reading the card; a test fails if either is skipped
- [ ] `DEFAULT_LAYOUT` in `simulation/twin/params.py` is the enclosed layout and the whole suite passes (this one line in sim's file is allowed here)
- [ ] `IN_MOUTH_MM` (now 34.15 mm through `P.POCKET_MOUTH_MM`) is confirmed or set on purpose, with the reason; the finding says whether it must differ for a tray mouth
- [ ] The eight transitions T-0063 lists as unexercised (power loss, blocked mouth) have tests, or the finding names the ones left
- [ ] `STATE_MACHINE.md` and the executable model still agree (`test_icd05.py` green)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1757-synth from the findings merged on 2026-12-04 (T-0063).
