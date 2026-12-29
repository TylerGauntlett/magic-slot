---
id: T-0531
title: Hold the calibration figures that the bench pages and thresholds quote to their sources, by a check
lane: qa
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0522]
needs: none
outputs: [lanes/qa/release_checks.py, lanes/qa/findings/T-0531.md]
claimed_by:
---

## Goal

TH-H5, TH-J2c, TH-J2d and the lines of B-002 and B-006 that repeat them quote what the calibration job does. They went stale twice without a check turning red (T-0288, T-0522). A change of the search
then turns `release checks` red until the figures follow.

## Context

- `lanes/qa/findings/T-0522.md`: "What was corrected" lists every quoted place; "Proposed next tasks" says how
- Sources to read, not to recompute: `docs/interfaces/ICD-03-motion.md` section 6 (b)'s tables, `JOINT_STOPS` in `simulation/twin/test_calibration.py` (read as text; `release checks` must not import the twin)
- Check 7 of `release_checks.py` and its self-test: find both with `git grep -n`. If the file lies elsewhere than `outputs` says, correct `outputs`
- B-006 also quotes sweep points that `JOINT_STOPS` does not hold (0.12, 0.15, 0.35 mm): say which figures stay unheld

## Acceptance criteria

- [ ] The check fails, naming the page and the figure, when TH-H5's worst pocket at 0.050 or a `JOINT_STOPS` count differs between its source and any page that quotes it; the self-test shows each failing.
- [ ] A figure whose source no longer has it fails too, and is not passed over silently.
- [ ] The workflow's path filter covers the sources (`lanes/sys/check_trigger_paths.py` passes). The finding lists the quoted figures that stay unheld and why.
- [ ] `release checks` and `board` pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Running a sweep in CI. Moving any pass mark.

Created by R-20261229-1344-reviewer (2026-12-29) from T-0522's finding (#741).
