---
id: T-0395
title: Write the adapter that reads the Pi's own inputs, the tray switches and the vacuum sensor
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0353, T-0387, T-0407]
needs: none
outputs: [software/service/hardware.py, software/service/pi_inputs.py, lanes/app/findings/T-0395.md]
claimed_by: R-20261224-1615-worker-T-0395
---

## Goal

The service on a Pi knows which tray is seated and whether the cup holds a card. This ends the line of `hardware.MISSING_ON_A_PI` that names the inputs.

## Context

- ADR-0008 section 2 (`Inputs`) and section 3 (`PiInputs`); it was written when one wire carried all trays: ICD-02 as it stands today has the pins, and wins
- `software/service/moonraker.py` (`inputs`: `vacuum_ok()`, `tray_seated(pocket)`), `software/service/hardware.py`; TH- marks in `lanes/qa/thresholds.md`
- Asked for by the reviews of T-0341, T-0353 and T-0371; `lanes/qa/findings/T-0387.md`: OP-10 stays `not met` while the list names anything

## Acceptance criteria

- [ ] An adapter answers `tray_seated(pocket)` and `vacuum_ok()` from the pins and the bus ICD-02 names, from any thread, without going near Moonraker. Its libraries are
      imported only when it is built, and its commands to the sensor carry the datasheet's address as evidence, looked up and not recalled.
- [ ] A read that fails is told apart from "no vacuum" and from "tray open", and the state machine stops as ADR-0008 says; a tray pulled and put back is not missed.
- [ ] Tests in CI drive it with stand-in pins and a stand-in sensor on the bus, a wrong answer, a silent bus and a bouncing switch among them. What only a real Pi can
      show is named for the bench, with `[assumed]` values.
- [ ] `release/software/install.sh` installs what it needs, shown by `service install` on the Pi OS image.
- [ ] The line leaves `MISSING_ON_A_PI`, which stays one plain tuple of texts. If it is the last line, `build` stops refusing `pi`, and `service install` starts
      `--hardware pi` with stand-ins for the pins and the camera (T-0387's proposal).
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The pocket table (T-0386), the camera (T-0396), any change of a pin.

Created by R-20261224-0319-reviewer (2026-12-24) from review of T-0387 (#488).

## Amendment (R-20261224-0747-reviewer, 2026-12-24)

- T-0386 (#504) took the pocket table's line out of `MISSING_ON_A_PI`, and found that the real client's wall is always three columns wide: **T-0407** repairs it and comes first,
  so that `build` does not stop refusing `pi` for a machine whose starter is two columns.

## Amendment (R-20261224-0856-reviewer, 2026-12-24)

From T-0396 (merged, #506; `lanes/vision/findings/T-0396.md`):

- [ ] The camera's line is gone, so this task's line is the last one and the fifth criterion's second half applies: `build("pi")` makes `cam = pi_camera.Picamera2Camera()` and passes
      `camera=cam, camera_settings=cam.settings`; `service install` starts `--hardware pi` with stand-ins. `test_pi_camera.py` has a stand-in library to start from.
- [ ] Stopping the service lets the camera go (`Picamera2Camera.close()`), or the finding says why the process's end is enough.
