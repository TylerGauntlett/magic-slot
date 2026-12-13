---
id: T-0262
title: Build the guide pages in CI and publish them as an archive the install can pin
lane: demo
phase: F1
status: claimed
priority: 2
model: opus
depends_on: []
needs: none
outputs: [demo/, .github/workflows/, release/guide/, lanes/demo/findings/T-0262.md]
claimed_by: R-20261213-1756-worker-T-0262
---

## Goal

The install's `GUIDE_TAG` has something to point at: a `guide-YYYYMMDD` release carrying `guide-pages.tar.gz` and its SHA256, built from `release/guide/` by a workflow.

## Context

- `lanes/fw/findings/T-0212.md`: `release/firmware/install.sh` places guide pages the way it places the index, but `GUIDE_TAG` in `release/firmware/versions.env` is empty because nothing publishes them. OP-10 names it.
- The index's publish job (`.github/workflows/vision-index.yml`, T-0209) is the pattern: a release, an asset, a checksum, write permission on one job only.
- T-0256 fixes the install's archive check (bypassable under `pipefail`); keep the archive small and flat so that check stays simple. Do not edit `release/firmware/` here: propose the pin to fw.
- `release/guide/STYLE.md`; only `ASSEMBLY.md` is drafted, the other two guides are outlines (T-0207). Build what exists.

## Acceptance criteria

- [ ] A workflow (dispatch, and on `main` when `release/guide/**` changes) builds the pages to static HTML and, on dispatch only, publishes `guide-pages.tar.gz` with its SHA256 on a `guide-YYYYMMDD` release; pull requests build and do not publish.
- [ ] The build fails on a broken link or a missing picture; a test plants one.
- [ ] One dispatched run is recorded in the finding (run id, tag, checksum) `[verified: <run url>, <date>]`, and the finding gives fw the two lines for `versions.env`.
- [ ] `python3 lanes/sys/check_trigger_paths.py` passes; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- Pinning it in `versions.env` (fw). The app reading the pages from `~/card-catalog/` (app, proposed).

Created by R-20261211-0624-synth (2026-12-11).
