---
id: T-0256
title: Close the install script's review defects: the archive check, a re-run over a newer index, and the swap
lane: fw
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [release/firmware/, .github/workflows/fw-pi-install.yml, lanes/fw/findings/T-0256.md]
claimed_by: R-20261213-1537-worker-T-0256
---

## Goal

`release/firmware/install.sh` cannot be made to accept an unsafe guide archive, never replaces a newer index without saying so, and survives being interrupted. It runs on Tyler's Pi; these are the defects review found in T-0212.

## Context

- `sync/runs/R-20261210-2348-synth.md` (review of #285) and `lanes/fw/findings/T-0212.md`.
- **Lines 372 to 373:** the archive listing is piped into `grep -q` under `pipefail`. With a long listing `tar` gets SIGPIPE, the pipeline returns 141 and the `if` reads false: review got an archive with a symlink first and 6,000 files accepted. Capture the listing first. The pinned SHA256 limits who can do this, and `GUIDE_TAG` is empty today.
- **Lines 319 to 353:** any installed index that is not the pinned pair is replaced by the pin on a re-run, the newer one pushed to `previous/`. The README says "either way". Decide what a re-run does over an index newer than the pin (the service or a person may have updated it) and make the README say it.
- Lines 347 to 353: the swap is two `mv`s; a crash between them, then a re-run, replaces the good `previous/` with a lone `index.json`. Line 311: a checksum mismatch leaves `.staging-index` (about 11 MB). Line 308: `curl` without `--proto '=https'`. Lines 304 to 306: every file in `incoming/` is hashed and none is cleaned up. Line 67: `online` is a TCP connect to github.com:443 only.
- The download-path checksum refusal is tested for `index.json` only, not `index.npz`.
- T-0213 (the Pi OS image run) is separate; `fw-pi-install` is flaky on Moonraker 503 while Klippy restarts (a re-run decides it).

## Acceptance criteria

- [ ] `test-install.sh` has an archive with a symlink or `..` entry among several thousand files and the install refuses it; it fails on the old lines (show it).
- [ ] A re-run over an index newer than the pin does what the README says, is tested, and never discards an index without a line saying where it went.
- [ ] The swap is safe against an interruption at any point (tested by stopping between steps); a failed checksum leaves no staging files; the refusal is tested for both index files.
- [ ] `fw-pi-install` passes twice in a row in CI; shellcheck clean. Every number that matters carries an evidence tag; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The real Pi OS image (T-0213). Publishing a guide archive (demo, proposed). ICD-06's wording (T-0258).

Created by R-20261210-2348-synth (2026-12-11).
