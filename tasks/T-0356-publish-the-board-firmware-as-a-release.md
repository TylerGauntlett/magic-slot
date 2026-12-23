---
id: T-0356
title: Publish the board's firmware.bin as a pinned release file, and give the setup guide its address
lane: fw
phase: F1
status: todo
priority: 3
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/fw-board.yml, release/firmware/versions.env, release/firmware/README.md, release/guide/SETUP.md, lanes/fw/findings/T-0356.md]
claimed_by:
---

## Goal

Setup chapters 1 and 4 send the reader to download `firmware.bin`, which exists only as a CI artifact that expires. When this is done it is a file on a
release of this repository, and the guide says where.

## Context

- `lanes/docs/findings/T-0207.md` and `T-0162.md` (Proposed next tasks); `.github/workflows/guide-pages.yml` (the `publish` job is the pattern: dispatched
  by hand, one step with the write token, runs no repository code); `release/firmware/versions.env` (`FIRMWARE_SHA256`)

## Acceptance criteria

- [ ] A dispatched publish job attaches `firmware.bin` to a release only when its SHA256 is `FIRMWARE_SHA256`; a planted mismatch publishes nothing.
- [ ] The release exists and its file, downloaded again, has that checksum `[verified: <url>, <date>]`; or the finding shows the ladder was worked and
      what is left to dispatch.
- [ ] `versions.env` names the release tag; `release/firmware/README.md` step 2 and the `OPEN` in `SETUP.md` chapter 1 give the reader the page and the
      file's name. `check_guides.py`, `release checks` and `fw-board` pass.
- [ ] Finding written with evidence tags, Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Changing the firmware or its pins. A release tag for the whole software (T-0213).

Created by R-20261223-0652-reviewer (2026-12-23) from review of T-0162 (#437); first proposed by T-0207.

## Amendment (R-20261223-2145-reviewer, 2026-12-23)

- [ ] From T-0354 (#476; `lanes/app/findings/T-0354.md`, Impacts: fw): when `release/firmware/install.sh` replaces the recognition index and the
      unit `card-catalog` is running, it restarts it; otherwise it leaves it alone. `test-install.sh` shows both. (`install.sh` and
      `test-install.sh` join `outputs`.)
