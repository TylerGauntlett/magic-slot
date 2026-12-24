---
id: T-0386
title: Keep the pocket table in one file that the service and the twin both read
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0353]
needs: none
outputs: [software/service/hardware.py, simulation/twin/params.py, docs/interfaces/ICD-01-mechanical.md, lanes/app/findings/T-0386.md]
claimed_by: R-20261224-0638-worker-T-0386
---

## Goal

A real machine's service knows where its pockets are without importing the twin, and the two still cannot differ. This ends the first line of
`hardware.MISSING_ON_A_PI`.

## Context

- `lanes/app/findings/T-0353.md`, "The pocket table"; `software/service/hardware.py` (`drawn_wall`, `DrawnWall`, `MISSING_ON_A_PI`)
- ICD-01 sections 2 and 3 (positions, roles, trays, the station); `simulation/twin/params.py` (`MVP_WALL`, `Wall.layout`) and `default_pockets` in `twin.py`
- Walls of two, three and four columns (ADR-0027): the service learns the count from `MEASURE_WALL`

## Acceptance criteria

- [ ] One data file holds what ICD-01 sections 2 and 3 give a machine, and ICD-01 names it. The twin and `hardware.drawn_wall` both build their wall from it.
- [ ] `hardware.drawn_wall` imports nothing from `simulation/`; whatever else `software/service` still takes from the twin at run time on a Pi (`moonraker.py` imports
      `KlipperError` and `MotionError`) is moved or listed in the finding.
- [ ] A test fails when the file and ICD-01's tables disagree, and one shows every wall size gives the same pockets as before the change.
- [ ] The line leaves `MISSING_ON_A_PI`; the program still refuses `pi`, naming the inputs and the camera.
- [ ] Every workflow that reads the file starts when it changes (`lanes/sys/check_trigger_paths.py`).
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The Pi's own inputs, the camera adapter, any change of a position.

Created by R-20261223-1910-reviewer (2026-12-23) from review of T-0353 (#467).
