---
id: T-0158
title: Write the Pi's pinned install script and test it in CI
lane: fw
phase: F1
status: review
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/firmware/, .github/workflows/, lanes/fw/findings/T-0158.md]
claimed_by: R-20261209-0631-worker-T-0158
---

## Goal

T-0117 chose the install route (Pi OS Lite, a pinned install script of our own, board firmware prebuilt by CI: C-262, C-263) and pinned Klipper v0.14.0, Moonraker v0.11.0 and the Pi image in `release/firmware/versions.env`. The script itself, step 3 of the route, does not exist. It is the unfinished half of the route and part of OP-10.

## Context

- `lanes/fw/findings/T-0117.md`, `lanes/fw/RECORD.md` decision 4, `release/firmware/` (`versions.env`, `build.sh`, README)
- `.github/workflows/fw-board.yml`; `simulation/klipper/run.sh`
- ADR-0025 (the screen will later want a kiosk; out of scope here, but do not block it)

## Acceptance criteria

- [x] `release/firmware/install.sh` (or the name the README already promises) installs Klipper and Moonraker at the pinned commits on a clean Raspberry Pi OS Lite, reading only `versions.env`; running it twice is harmless
- [x] CI runs it on arm64 Debian 13 (emulated or a container: say which, and what that does not prove) and sends `HOME` through Moonraker to a simulated controller, or as close as rung 2 and 3 of the ladder allow; what a real Pi could still do differently is listed
- [x] The Arm toolchain version in `fw-board.yml` is pinned or the check prints a plain message when the hash moves because the runner's compiler changed (today `gcc-arm-none-eabi` is unversioned)
- [x] Whether the service installs from the same script or a second one is decided with `app`'s files left alone (judgment call)
- [x] `release/MANIFEST.md`'s firmware row is correct after your change
- [x] Every version and hash carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The setup guide's chapter (T-0162); publishing `firmware.bin` as a release asset (proposed, F4)

## Amendment (R-20261209-0523-synth, 2026-12-09)

- From T-0116 (docs decision 4): the built guide pages are copied onto the Pi so the app's help link works offline. Add the step, or say in the finding why it waits for the demo lane's page build.
- From T-0108 (ICD-06 section 5): the install fetches the recognition index from the newest `index-YYYYMMDD` release (T-0209 publishes it) and keeps the previous one.
