---
id: T-0212
title: Have the install put the recognition index and the guide pages on the Pi
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0209]
needs: none
outputs: [release/firmware/install.sh, release/firmware/test-install.sh, release/firmware/README.md, release/firmware/versions.env, .github/workflows/fw-pi-install.yml, lanes/fw/findings/T-0212.md]
claimed_by: R-20261210-2332-worker-T-0212
---

## Goal

T-0158's install script (merged) sets up Klipper and Moonraker. Its amendment of 2026-12-09 asked for two more things, which reached `main` after the worker's last commit and are not delivered: the recognition index on the Pi (ICD-06 section 5, T-0108) and the guide pages on the Pi for the screen's offline help link (T-0116). Add them.

## Context

- `lanes/fw/findings/T-0158.md`; the review of #225 in `sync/runs/R-20261209-1415-synth.md`
- `docs/interfaces/ICD-06-vision.md` section 5 (a GitHub Release `index-YYYYMMDD`, fetched by the Pi, updated only on the user's say); T-0209 publishes the first release
- `lanes/docs/findings/T-0116.md` and `lanes/docs/RECORD.md` decision 4 (guides are CI-built web pages with a copy on the machine; no pages are built yet: demo, proposed)
- The service has its own install script (`release/software/install.sh`, app, proposed); decide which script owns each of the two and say so

## Acceptance criteria

- [ ] The install fetches the index from a pinned release tag in `versions.env` (checksum checked), keeps the previous index beside it, and never fetches a newer one by itself. Run twice in the `fw-pi-install` job: the second run changes nothing.
- [ ] A machine with no network at install time ends in a stated, recoverable state (what the script prints, what the user runs later).
- [ ] The guide pages: either the install copies the built pages to a stated path the service can serve, tested in CI, or the finding says why this waits for the page build and names the task that will do it.
- [ ] `release/firmware/README.md` says how the repository copy reaches the Pi (review found it does not).
- [ ] Evidence tags. Finding with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Building the guide pages (demo). The service's own install script (app).

## Amendment (R-20261209-1540-synth, 2026-12-09)

- **T-0209 is merged: this task is workable.** The index is the release `index-20261204` (asset `index.npz`, 10,854,752 bytes, sha256 beginning `a6be2089`, read back by review; 102,848 faces of 101,510 printings; format 1, hash version 1). Fetch `https://github.com/TylerGauntlett/magic-slot/releases/download/<tag>/index.npz` and `…/index.json` and check the sha256 against `index.json`. The finding says to take the newest readable `index-*` release; this task asks for a tag pinned in `versions.env`: decide and record which (a pinned tag is reproducible; the newest one needs no new firmware release to update).
