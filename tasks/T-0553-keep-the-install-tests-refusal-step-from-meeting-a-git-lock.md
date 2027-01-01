---
id: T-0553
title: Keep the Pi install test's refusal step from meeting a git lock, so the order point's reading is not red by accident
lane: fw
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [release/firmware/test-install.sh, .github/workflows/fw-pi-install.yml, lanes/fw/findings/T-0553.md]
claimed_by: R-20270101-0126-worker-T-0553
---

## Goal

The `order point` job's reading at `main` eb9c9292 (run 52618612050) printed OP-10 "not met" for two reasons. One is known (the guide pin, closed last). The other was an accident: `fw-pi-install` run 52620024647, job "install.sh on arm64 Debian 13", ended with exit 128 in step 8a of `release/firmware/test-install.sh` ("an edited file in ~/klipper when the pin moves"): the two `ok:` lines printed, then the test's next `git` call met `/home/pi/klipper/.git/index.lock` ("Another git process seems to be running"). The same commit's Pi OS job and every run on `main` before and after were green. After this task that step cannot meet a lock another process still holds, so a red `fw-pi-install` is a fault again, also at the commit that is declared.

## Context

- Run 52620024647, job 162831889803: read the failed step's log around "8a." (`gh api repos/TylerGauntlett/magic-slot/actions/jobs/162831889803/logs`); do not re-run the whole workflow to look.
- `release/firmware/test-install.sh` section 8 (find with `grep -n '8a\.'`), and what `install.sh` leaves running in `~/klipper` when it refuses (a `git status`, a fetch, the service's own start).
- Which process held the lock is not known. Say so if the log does not show it; T-0545 (app) is the model for a timing fault found by sending the event at chosen moments.
- An edit of this file starts `fw-pi-install` (about 20 min, both images).

## Acceptance criteria

- [ ] The finding says which two git processes could meet in step 8a, with the log lines, or says that the log does not show it and what was tried.
- [ ] The test waits for, or does not start beside, the other process (never by deleting `index.lock` under a live process and never by a blind sleep alone); if `install.sh` itself can leave a git process behind when it refuses, that is corrected in `install.sh` and its row in `SETUP.md` still holds (`guide pages`).
- [ ] The step is shown not to fail in 20 repeats in one CI job run by hand on the branch (a loop in a dispatch, removed or kept behind an input), on the Debian 13 image where it failed.
- [ ] `fw-pi-install`, `guide pages` if `SETUP.md` or `install.sh` changed, and `board` pass. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The guide pin and the card data's pin (OP-10's other reason; T-0538). `service install` (T-0545, merged).

Created by R-20261230-0641-synthesizer (2026-12-30) from the reading of `order point` run 52618612050 (C-2528).
