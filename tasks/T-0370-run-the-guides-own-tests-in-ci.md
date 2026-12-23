---
id: T-0370
title: Run the guides' own tests in CI, and write when a full calibration must be run again
lane: docs
phase: F1
status: review
priority: 2
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/guide-pages.yml, release/guide/USER_MANUAL.md, release/guide/SETUP.md, lanes/docs/check_guides.py, lanes/docs/test_check_guides.py, meta/PROTOCOL.md, lanes/docs/findings/T-0370.md]
claimed_by: R-20261223-2302-worker-T-0370
---

## Goal

`pytest lanes/docs` runs on every pull request that touches the guides or the parts they name, so a part missing from the assembly guide's table
turns a check red. Four reviews found it failing on `main` with no workflow running it. The manual says when to calibrate again.

## Context

- Review notes of T-0162, T-0172, T-0296, T-0327: one test fails on `main` (rows for `bin_tower_stop` and the two deck plates; T-0292 and T-0301 hold
  them, and T-0345's amendment). Do not write those rows here
- `meta/PROTOCOL.md`, "Checks that must be green" (a new workflow must be named there, T-0173); T-0250 (sys) owns the trigger-path checker
- Review note of T-0323: after changing the suction cup, run a full calibration (`lanes/docs/INBOX.md`). Found at that review: a catalog restored
  from an old backup puts older offsets back in the firmware without a word

## Acceptance criteria

- [x] `pytest lanes/docs` runs in a workflow on pull requests, with path filters that cover `release/guide/**`, `lanes/docs/**`, cad's manifest and the
      register. Say in the finding why it is a job of an existing workflow or one of its own.
- [x] The test that fails on `main` today is either green because its rows have merged, or marked expected-to-fail **by task id** (T-0292, T-0301,
      T-0345) so that it turns red again the day those rows are in and the mark is stale. Never skipped.
- [x] The workflow is named in `meta/PROTOCOL.md`'s list, as must-be-green or advisory, with the reason.
- [x] The manual says to run a full calibration after the suction cup is changed and after a catalog is restored from a backup, where a reader looks
      for each. If the service should ask for it itself, that is a proposed task for `app`.
- [x] Evidence tags; finding written with Impacts, Proposed next tasks and Judgment calls.

## Out of scope

- The missing table rows themselves; the cold read (T-0355); a new guide release and pin (T-0329).

Sources: review notes T-0162, T-0172, T-0296, T-0323, T-0327.

Created by R-20261223-1241-synthesizer (2026-12-23) from the review notes named above.
