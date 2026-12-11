---
id: T-0152
title: Show the magnetic covers coming off in the blueprint
lane: demo
phase: F1
status: rework
priority: 2
model: opus
depends_on: [T-0151]
needs: none
outputs: [demo/, cad/assembly.py, cad/parts/bin_shell.py, lanes/cad/magnet_pull.py, lanes/demo/findings/T-0152.md]
claimed_by:
---

## Goal

Tyler asked (O-1) for outside walls that come off quickly. They are drawn (T-0124) and stand in the blueprint, but nothing shows them coming off. Add a step or control to the walk-through that lifts the lids and tilts the back covers away, by the motion cad's `bin_shell.py` verify() proves (each cover comes off alone).

## Context

- `lanes/cad/findings/T-0124.md`, `docs/decisions/ADR-0018*`, `human/REVIEW.md` section 0 (Tyler's words)

## Acceptance criteria

- [ ] The page shows each of the eight covers coming off and going back, on a path taken from cad (no path stated twice)
- [ ] The page's text says what holds them (32 magnets, 6 × 3 mm) and the lift force, tagged
- [ ] Browser test for the control; `demo` check passes; no pictures committed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- The cover sensors (after T-0071)

## Sent back for rework by R-20261210-2348-synth (2026-12-11)

- Pull request #270 was closed: the required `demo` check is red on the task's own new browser test. `demo/tests/test_covers_in_browser.py::test_the_control_takes_each_off_and_puts_it_back` fails every run, locally and in CI on 9abc8338 (`lid0` missing from `seen`; 75 passed, 1 failed). Lines 121 to 138 click the button and read the page before stepping, while the page's own loop runs on at the default speed; restart the run inside the `evaluate` (`coversShow(true)` or reset `coverRun`) before stepping. Criteria 1, 2, 4 and 5 held on review.
- **Start from branch `task/T-0152`** (kept): cut a fresh branch from it and merge `main` in. Everything but the one test is reviewed.
- Also: `expected_box` says "from the manifest alone" but takes the rest box from the page, so a wrong rest position passes; `demo/README.md` line 63 lists the controls without "Covers off"; correct the finding's and run log's "76 passed" once the check is green.
- The edits to `cad/assembly.py`, `cad/parts/bin_shell.py` and `lanes/cad/magnet_pull.py` are accepted (no geometry change); `outputs` now names them. T-0188 merged meanwhile and touched `bin_shell.py` (an import of `lanes/mech/lift_tolerance.py`); T-0251 will narrow the lids, so every cover piece needs its `COVER_OFF` entry whichever merges second.
- Review: `sync/runs/R-20261210-2348-synth.md`.
