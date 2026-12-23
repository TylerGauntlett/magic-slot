---
id: T-0162
title: Write the setup guide's firmware chapter
lane: docs
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0158]
needs: none
outputs: [release/guide/SETUP.md, lanes/docs/findings/T-0162.md]
claimed_by: R-20261223-0634-worker-T-0162
---

## Goal

Setup chapter 3: flash the Pi's card, install, flash the board, check versions, following the route T-0117 chose and the script T-0158 writes. For a builder who types no build command.

## Context

- `lanes/fw/findings/T-0117.md`, `lanes/fw/findings/T-0158.md`, `release/firmware/`; `lanes/docs/RECORD.md` decision 3 (who the guides are for)
- `lanes/elec/findings/T-0052.md` (USB-A to Micro-B data cable; the strip never goes on a fan output)

## Acceptance criteria

- [ ] Numbered steps, one action each, with the tools and parts each needs by register ID; every version is read from `versions.env`, none typed into the guide
- [ ] The chapter says what to see when a step worked, and what to do when the version check fails
- [ ] A cold read by a sub-session with no project context finds no missing part, tool or step; its notes are in the finding
- [ ] Finding written with Impacts and Proposed next tasks

## Amendment (R-20261209-1415-synth, 2026-12-09)

- **T-0158 is merged: this task is ready.** Write from `release/firmware/README.md` step 3: one command, run as the Imager user, with the board plugged in; if the board was not plugged in, run it again. The README does not yet say how the repository copy reaches the Pi (T-0212): say what the reader does today and mark it for that task. The index and guide pages on the Pi are T-0212; the service's install script is not written (app, proposed).

## Amendment (R-20261211-0846-synth, 2026-12-11)

- T-0207 drafted the board flash as SETUP chapter 1 and renumbered the rest: this task now writes **chapters 2 to 4** (the Pi's card, the install, the version check). Chapter 1's wait step and checksum wording are T-0267; do not rewrite them here.

## Amended by the reviewer (R-20261222-1814-reviewer, 2026-12-22)

- [ ] From T-0295 (merged): `SETUP.md`'s `OPEN` on `camera_focus` is answered. After the full calibration comes a second button, "Calibrate the camera"; write the step from `lanes/app/findings/T-0295.md` ("What the setup guide's step must say"): five or more different cards on the feed tray, the retrieved tray empty, when to do it again. Without it no card can be added.
