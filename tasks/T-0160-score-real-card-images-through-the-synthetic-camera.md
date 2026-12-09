---
id: T-0160
title: Score real card images through the synthetic camera
lane: vision
phase: F1
status: claimed
priority: 2
model: opus
depends_on: [T-0157]
needs: none
outputs: [software/recognition/, lanes/vision/findings/T-0160.md]
claimed_by: R-20261209-1512-worker-T-0160
---

## Goal

The synthetic camera (T-0042) has only ever photographed stand-in cards, because sessions cannot reach Scryfall. The `vision real` Actions job can. Put real images through the camera so recognition is scored on degraded photographs of real cards, not on clean scans.

## Context

- `lanes/sim/findings/T-0042.md` (`synth_compatible_photograph`, the README's note on `real_eval.py`); `simulation/camera/`
- `software/recognition/real_eval.py` and its workflow; C-35, C-37 (degraded copies exist only in memory on the runner)

## Acceptance criteria

- [ ] `real_eval.py` can photograph each real image through the camera at the three levels and scores name, printing, confident and confident-and-wrong per level, in CI
- [ ] The result is tagged as computed on `[assumed]` degradation, never as `[measured]`, and the finding says what it is and is not evidence for
- [ ] Run time stays inside what C-37 accepted, or the job is split and the finding says how
- [ ] Finding written with Impacts and Proposed next tasks

## Out of scope

- Fitting the degradation to B-001 (needs the bench)

## Amendment (R-20261205-2131-synth, 2026-12-05)

T-0157 is merged: the light and glare maps are no longer mirrored, `sim camera` runs the camera's tests in CI (19), and the `PiCamera` stub is gone. T-0042's harsh row now reads name 99 %, printing 93 %, confident 77 %, none confident and wrong. `accuracy.py` already takes `--levels`.
