---
id: T-0624
title: Have B-001 run the machine's own lens sweep on its flat card, with the short wait and a long one
lane: qa
phase: F1
status: todo
priority: 3
model: opus
depends_on: [T-0597]
needs: none
outputs: [human/bench/B-001-recognition-bench.md, lanes/qa/thresholds.md, lanes/qa/findings/T-0624.md]
claimed_by:
---

## Goal

B-001 finds the lens's best position from pictures half a dioptre apart, so to about 0.13 to 0.25, while B-007 step 3.8 (TH-F19) compares against it within 0.10. And a lens slower than `LENS_S` (0.5 s `[assumed]`) is found only
on the finished machine. After this task B-001 runs the service's own sweep on the stand, twice, which gives the best position to about 0.02 and shows a late lens before the machine is built.

## Context

- `lanes/qa/findings/T-0597.md` (the table of late lenses, Proposed next tasks); `human/bench/B-001-recognition-bench.md` step 5 and rows A3, A4
- `software/service/focus.py` (`Sweep`), `software/service/pi_camera.py` (`LENS_S`); ICD-06 section 1, "Focus"

## Acceptance criteria

- [ ] B-001 has lines to paste, after step 5, that run `focus.Sweep` with `pi_camera` on the flat card at `LENS_S` 0.5 and at 2.0, and print both best positions; the page says what a difference means. They have been run with a stand-in camera library.
- [ ] Row A3 takes that figure, and its "about 0.15 lower" agrees with B-007 step 3.8's allowance (0.21, where the sweep stops) or says why not. B-007 step 3.8 and TH-F19 still read right.
- [ ] No guide is edited, so the guide pin does not wait for this. `board` and what starts are green. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Changing `LENS_S` or the sweep.

Created by R-20270102-0548-reviewer (2027-01-02) from the review of T-0597 (#901).
