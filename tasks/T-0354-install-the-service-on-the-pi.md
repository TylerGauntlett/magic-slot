---
id: T-0354
title: Write the service's install script and its systemd unit, tested on the Pi's system in CI
lane: app
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0341]
needs: none
outputs: [release/software/, .github/workflows/, docs/interfaces/ICD-06-vision.md, lanes/app/findings/T-0354.md]
claimed_by: R-20261223-2021-worker-T-0354
---

## Goal

One documented command puts the service on a Pi beside the firmware install, so that switching the machine on starts it.

## Context

- `lanes/app/findings/T-0341.md` (Impacts: fw, docs; Proposed next tasks); `software/service/serve.py` (`STOP_S`, exit statuses), `requirements.txt` (apt only on a Pi)
- `release/firmware/install.sh` and `test-install.sh` for the pattern; ICD-06 section 5, "Fetch nothing at its own install"

## Acceptance criteria

- [ ] The script installs the service's packages from Debian, never with pip, puts the code in place, and a second run changes nothing. It downloads
      neither the index nor the guide pages.
- [ ] A systemd unit starts it after Moonraker, as the user that owns `~/card-catalog`, restarts it when it exits 1 and not when it exits 2, with
      `TimeoutStopSec` above `serve.STOP_S`. It listens on port 80 without running as root, or the finding says why it stays on 8080.
- [ ] CI runs the script on arm64 Debian 13 and the installed program answers `GET /status` there on the simulated machine. Until `--hardware pi` runs, the
      unit is installed disabled and the script says so.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The web app's files; "Check for an update"; the real adapters.

Created by R-20261223-0609-reviewer (2026-12-23) from review of T-0341 (#429).

## Amendment (R-20261223-0843-reviewer, 2026-12-23)

From T-0352 (merged, #439; `lanes/app/findings/T-0352.md`, Impacts):

- [ ] The Pi's host name is set before the service starts, or the unit passes `--name`: the service answers only its own names and numbers
      (ICD-04 section 1, "Whose requests"). The finding says what a second machine of the same name on the network gets.

## Amendment (R-20261223-1910-reviewer, 2026-12-23)

From T-0353 (#467; `lanes/app/findings/T-0353.md`, Impacts: app):

- [ ] At power-on the service waits for Moonraker to answer `/printer/info`, for a stated time, before the machine starts, in `serve.py` or in the unit: with no
      socket yet the first `HOME` is `link_lost`, a fault at every power-on. A test starts the service first and Moonraker (or its stand-in) after it.
