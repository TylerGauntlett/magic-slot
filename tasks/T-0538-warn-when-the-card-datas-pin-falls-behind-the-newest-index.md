---
id: T-0538
title: Warn when the pinned card data falls behind the newest published index, and move the pin when there is a newer one
lane: fw
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0500]
needs: none
outputs: [lanes/fw/, .github/workflows/, release/firmware/versions.env, release/firmware/README.md, release/firmware/install.sh, lanes/fw/findings/T-0538.md]
claimed_by: R-20261231-0242-worker-T-0538
---

## Goal

Since T-0500 the only way newer card data reaches a person is a newer release whose `INDEX_TAG` has moved. Nothing moves it: the monthly `vision-index` run publishes an `index-*` release (first due 2027-01-05) and
the pin in `versions.env` stays. After this task CI says so when the pin is behind, moving it is a written three-line step, and the install's own words no longer name a button the app does not have.

## Context

- `lanes/app/findings/T-0500.md`, "What it leaves open" and Impacts (`fw`)
- `lanes/fw/guide_pin.py` and `test_guide_pin.py`: the same warning for the guide pages; follow their pattern
- `release/firmware/versions.env` (`INDEX_TAG`, `INDEX_SHA256`, `INDEX_JSON_SHA256`, `INDEX_FORMAT`, `INDEX_HASH_VERSION`); `.github/workflows/vision-index.yml`; ICD-06 section 5 (`audit.renumbered_sets`: an index
  naming a set the software's `RENUMBERED_SETS` lacks needs the software changed first)
- "Check for an update" is still named as a source in `release/firmware/README.md` step 4 and three places in `install.sh` (`grep -n 'Check for an update'`); a test may quote the `index: kept` line

## Acceptance criteria

- [ ] CI prints a warning naming both tags when a published `index-*` release is newer than `INDEX_TAG`, and nothing when it is not; a test plants each case, and an unreachable release list is said, not read as "up to date".
- [ ] How to move the pin (the tag, the two checksums, the format, hash version and renumbered sets to compare) is written in `release/firmware/README.md`.
- [ ] If a newer index is published when this runs, the pin is moved in this pull request; if not, the finding says so with the date it looked.
- [ ] `README.md` and `install.sh` say what is true today: a newer index than the pin can only have been put there by hand; the app has no such button (ICD-06's contract for a later one is unchanged).
- [ ] `fw-pi-install`, `service` and `board` pass. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Building the button. How the index is built and published (vision). The guide's pin (OP-10).

Created by R-20261229-1816-reviewer (2026-12-29) from review of T-0500 (#755).
