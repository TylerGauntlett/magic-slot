---
id: T-0521
title: Open the app full screen on the tower's screen when the Pi starts, and turn its backlight off while the page is dark
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/software/install.sh, release/software/test-install.sh, release/guide/SETUP.md, lanes/app/findings/T-0521.md]
claimed_by: R-20261229-1124-worker-T-0521
---

## Goal

ADR-0025 puts a screen on the tower that shows the app from the moment the Pi starts. The page is built (`?screen=machine`) and since T-0498 it paints itself black after the dim time,
but nothing opens it there, and a black page still leaves the backlight on. After this task the install script sets both up, so the screen a buyer mounts works without a phone.

## Context

- `docs/decisions/ADR-0025*` (decision on the screen, "Kiosk at boot" in its consequences) and `software/app/wireframes.html`, the "Machine" frames and their notes (page scale of 2, opens on Home, the local start pages)
- `lanes/app/findings/T-0429.md` and `lanes/app/findings/T-0498.md` (both propose this), `darkens()` in `software/app/web/app.js`
- `release/software/install.sh`, `release/software/test-install.sh`, `.github/workflows/service-install.yml`: the pinned image is Raspberry Pi OS **Lite**, so a browser and something to show it on are part of the job
- `release/guide/SETUP.md`: the `OPEN` mark that starts "the app has a layout for the machine's own screen"
- T-0146 (memory and identification time with the screen running): name what this adds to it, do not measure

## Acceptance criteria

- [ ] `install.sh` installs and enables what opens the app's machine page full screen at boot, with no address bar, at the scale the wireframes give; without a screen connected the service still comes up and nothing restarts for ever.
- [ ] The backlight goes off while the page is dark and on again with it, by a route that opens nothing to the network, or the finding says why it cannot and what the screen does instead.
- [ ] `test-install.sh` checks in CI what can be checked without a panel: the unit starts after the service, its page is the machine's, a second install changes nothing. The finding lists what only the real panel can show, for the first build's bench page.
- [ ] The `OPEN` mark in `SETUP.md` is replaced by steps, and the user manual's sentence on the dark screen is true of what was built.
- [ ] `service install`, `service`, `guide pages` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The page keyboard and the QR code on the machine's screen. New routes in ICD-04 (frozen): if one is needed, propose the amendment.

Created by R-20261229-0811-reviewer (2026-12-29) from the review of T-0498 (#732).
