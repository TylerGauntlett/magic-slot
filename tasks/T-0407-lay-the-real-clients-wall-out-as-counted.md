---
id: T-0407
title: Lay the real client's wall out again when the machine counts a width that is not three columns
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0386]
needs: none
outputs: [software/service/moonraker.py, software/service/hardware.py, lanes/app/findings/T-0407.md]
claimed_by: R-20261224-1342-worker-T-0407
---

## Goal

A real machine of two or four columns works as one of three does. Today `MoonrakerMotion` takes its wall once, from `drawn_wall()`, before anything is counted,
so it is always three columns wide. The 2 x 2 starter is the smallest machine a person can build, so this comes before `build` stops refusing `pi`.

## Context

- `lanes/app/findings/T-0386.md`, "A defect found": what happens at four columns (the new column stays `uncalibrated`, no error is shown) and at two (the first start says a
  column is missing)
- `software/service/moonraker.py` (`MoonrakerMotion.__init__`, `wall_columns`), `hardware.drawn_wall(columns)`, which builds any width since T-0386; `software/service/wall.py`
  and `calibration.py` (`check_columns`); the twin's machine does it right and is the control
- ADR-0027 section 6 and ICD-03's `MEASURE_WALL`

## Acceptance criteria

- [ ] After the machine has counted its columns, the real client's `pockets`, `wall` and `layout` are those of `drawn_wall(columns)`, and nothing that read them earlier keeps the old ones.
- [ ] A new catalog on a machine of two, three or four columns is made with the columns counted, and the first start reports no missing column.
- [ ] A column added to an existing machine ends `ready` after its calibration, with an offset sent for each of its pockets, as on the twin itself.
- [ ] Tests in CI show the three points above through `MoonrakerMotion`, not only through the twin, and fail on `main` as it was before this task.
- [ ] A count outside two to four columns, or none yet, is an error that is told and never a wall of three assumed.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The Pi's inputs (T-0395), the camera (T-0396), any change of a position or of the firmware.

Created by R-20261224-0747-reviewer (2026-12-24) from review of T-0386 (#504).
