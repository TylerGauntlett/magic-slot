---
id: T-0299
title: Pin the guide pages release in the install, write the one-minute wait into the firmware README, and zero wall_travel when a cover opens
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/firmware/versions.env, release/firmware/install.sh, release/firmware/README.md, simulation/klipper/config/machine.cfg, lanes/fw/findings/T-0299.md]
claimed_by: R-20261222-1912-worker-T-0299
---

## Goal

Release `guide-20261213` exists (T-0262) but the install does not pin it: `versions.env` has no `GUIDE_TAG` or
checksum, so `fw-pi-install` never installs the real archive. Two small leftovers ride along: `release/firmware/README.md`
step 2 still says "power the board, wait, power off" where the setup guide now says one full minute with the maker's
citation (T-0267); and the cover loop's `press_gcode` zeroes `wall_columns` but keeps the last `wall_travel`, unlike a
restart (T-0263).

## Context

- `lanes/demo/findings/T-0262.md` (the tag, the asset's SHA256, "Proposed next tasks"); ICD-06 section 5 "The guide pages".
- `lanes/docs/findings/T-0267.md` (step 1.6 and its citation); `lanes/fw/findings/T-0263.md` (`_SIM_RESTART`, `check_shims`).
- A dispatch of `guide-pages` from `main` after later guide edits makes a newer tag: pin whichever is current when you
  start, and say which. T-0213 also edits `release/firmware/`; merge `main` first. T-0294 (vision) names the pin in ICD-06.

## Acceptance criteria

- [ ] `versions.env` pins the guide release's tag and SHA256; `install.sh` fetches, verifies and unpacks it where ICD-06
      section 5 says, refuses a wrong checksum by name, and keeps the offline route; `fw-pi-install` installs the real archive.
- [ ] `README.md` step 2 gives the one-minute wait with its citation `[verified: <url>, <date>]`.
- [ ] `press_gcode` zeroes `wall_travel` with `wall_columns`; `test_macros.py` has a case that fails on today's config;
      ICD-03 changes only if a stated variable does.
- [ ] `fw-board`, `fw-pi-install`, `sim-klipper` and `sim e2e` green on the pull request's head (a flaky
      `fw-pi-install` is decided by one re-run).
- [ ] Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Running the install in the Pi OS image (T-0213). Rendering the guide's pictures (demo, proposed).

Created by R-20261214-1504-synth (2026-12-14).
