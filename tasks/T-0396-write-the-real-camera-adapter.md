---
id: T-0396
title: Write the camera adapter that takes the station's photo on a Pi with Picamera2
lane: vision
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0353, T-0387]
needs: none
outputs: [software/service/hardware.py, software/service/pi_camera.py, lanes/vision/findings/T-0396.md]
claimed_by: R-20261224-0707-worker-T-0396
---

## Goal

The service on a Pi takes the picture that recognition reads. This ends the line of `hardware.MISSING_ON_A_PI` that names the camera.

## Context

- ADR-0008 section 2 (`Camera`) and section 3 (`Picamera2Camera`); ICD-06 section 1 (the frame, the fixed focus, exposure and gain)
- `simulation/camera/camera.py`, the note after `TwinCamera`: a version written from memory was deleted (T-0157); this one is written against the Picamera2 manual
- `software/service/hardware.py` (`camera_settings()` returns what the camera was set to, and does not ask it)
- Asked for by the review of T-0353; `lanes/qa/findings/T-0387.md`: OP-10 stays `not met` while the list names anything

## Acceptance criteria

- [ ] An adapter gives `capture()` as ICD-06 section 1 has it: size, colour order, focus off, lens, exposure and gain as last set. Every Picamera2 call and control name it uses
      carries the page it was looked up on.
- [ ] A camera that is missing, slow or gives a broken frame ends as outcome "none" with a reason, never as a crash or a hung card cycle.
- [ ] Picamera2 is imported only when the adapter is built. Tests in CI run it against a stand-in; where the real library installs on the Pi OS image, its
      names and signatures are checked there too, or the finding says why not. What only a real camera can show is named for B-001.
- [ ] `release/software/install.sh` installs what it needs, shown by `service install` on the Pi OS image.
- [ ] The line leaves `MISSING_ON_A_PI`, which stays one plain tuple of texts. If it is the last line, `build` stops refusing `pi`, and `service install` starts
      `--hardware pi` with stand-ins for the pins and the camera (T-0387's proposal).
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The Pi's inputs (T-0395), the pocket table (T-0386), recognition itself.

Created by R-20261224-0319-reviewer (2026-12-24) from review of T-0387 (#488).
