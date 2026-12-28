---
id: T-0455
title: Make the real-images scoring job fail on a certain and wrong answer, as the station-camera job does
lane: vision
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [software/recognition/, .github/workflows/vision-real.yml, lanes/vision/findings/T-0455.md]
claimed_by: R-20261228-1322-worker-T-0455
---

## Goal

T-0221 (#576) made the `station-camera` job of `vision real` red when an answer reported as certain is wrong. The `real-images` job beside it still only prints its count, so it stays green with a wrong one.

## Context

- `lanes/vision/findings/T-0221.md` (Proposed next tasks, Judgment calls); `camera_faults` and `cmd_eval` in `software/recognition/real_eval.py`
- `software/recognition/test_real_eval_camera.py`, `test_vision_real_workflow.py`; `lanes/qa/thresholds.md` (TH-R1a, TH-R1b)

## Acceptance criteria

- [ ] `real_eval.py eval --check` exits 1, naming the row, when an answer is certain and wrong under the pipeline's own rule, when a row has no photos, or when nothing was certain. The other rules the report compares are not held to 0.
- [ ] `vision-real.yml` runs it with `--check`, still keeps the report when it fails, and `test_vision_real_workflow.py` fails without the flag.
- [ ] Tests fail when the wrong count is fixed at 0 or taken from another rule's column.
- [ ] `vision real` is green on the branch; the finding cites the run with its counts, tagged.
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- The decision rule and its thresholds.

Created by R-20261225-1354-reviewer (2026-12-25) from review of T-0221 (#576).

## Amendment (R-20261226-1216-reviewer, 2026-12-26)

- [ ] From T-0468 (#614): `vision-real.yml` also runs `python3 lanes/vision/station_geometry.py`, which no workflow runs today. It exits 1 when `synth.StationBridge`'s typed figures drift from ICD-01
      section 5's bridge or when the bar enters a perfectly placed window. The files it reads join the path filter (`lanes/sys/check_trigger_paths.py` says which).
