---
id: T-0623
title: Run the two pasted blocks of B-007 step 3.8 (the lens position, the room light) in CI, as they stand on the page
lane: app
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0597]
needs: none
outputs: [software/service/test_focus.py, .github/workflows/service.yml, lanes/app/findings/T-0623.md]
claimed_by: R-20270102-1918-worker-T-0623
---

## Goal

B-007 step 3.8 has a person paste two blocks that read the service's own catalog, the station's record file and `pi_camera.py`, and change `LENS_S` with a `sed` line. T-0597 ran them by hand once; nothing in CI holds them,
so a renamed column, key or constant would be found at the first build. After this task a test takes them out of the page and runs them.

## Context

- `human/bench/B-007-first-build.md` step 3.8; `lanes/qa/findings/T-0597.md`, Evidence (how it was run by hand) and Proposed next tasks
- `software/service/test_focus.py` (its lens and its calibrated catalog); `software/service/moonraker_live/page.py` and `first_build.py` (how other blocks are taken from a page); `test_pi_camera.py`'s stand-in library

## Acceptance criteria

- [ ] Block (a), taken from the page, runs on a catalog that "Calibrate the camera" wrote and prints `apart` within 0.10 for a sound lens, at `dz` 0 and at one other value.
- [ ] Block (b)'s Python runs on the same calibration's `station-*.npz` with a stand-in camera library, and tells a brighter second picture from an equal one.
- [ ] The `sed` line changes exactly one line of `pi_camera.py`. One planted fault in each of the three turns the test red.
- [ ] `service` also starts on `human/bench/B-007-first-build.md` (`lanes/sys/check_trigger_paths.py` green). Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The page's text, unless a block is found wrong.

Created by R-20270102-0548-reviewer (2027-01-02) from the review of T-0597 (#901).
