---
id: T-0608
title: Give the simulated machine's camera a lens position, so sim e2e and the playground run the calibration's focus sweep
lane: sim
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0547]
needs: none
outputs: [simulation/, lanes/sim/findings/T-0608.md]
claimed_by: R-20270102-1346-worker-T-0608
---

## Goal

Since T-0547 "Calibrate the camera" sweeps the lens on each of its five cards (`software/service/focus.py`) and stores scale and focus. The simulated machine's camera has no lens, so `sim e2e` and the playground skip the sweep and only `test_focus.py` runs it, on drawn cards. After this task the simulated camera answers a lens position with a picture whose sharpness depends on it, and the end-to-end calibration runs the sweep as the Pi will.

## Context

- `lanes/app/findings/T-0547.md` (what the sweep does, where it stops, its 40 s); the review note's "Left open" is this task.
- `software/service/focus.py`, `software/service/test_focus.py`; `lanes/vision/bowed_focus.py` says where a sweep should stop.
- The simulated camera under `simulation/` and the playground's copy of it (`demo/play/`): find them with `grep -rn "lens\|focus" simulation/ demo/play/ --include=*.py -l`.
- C-2668 (T-0547) left the simulated camera without a lens so the playground's calibration stays quick; C-2700 keeps that for the playground if the sweep is slow in a browser, and asks for the lens in `sim e2e`, where the order point's end-to-end run is.
- ICD-06 sections 1 and 1a are Frozen: this task changes no name or field there.

## Acceptance criteria

- [ ] The simulated camera takes a lens position and blurs its picture by the distance from the position `bowed_focus.py` gives for the held card `[assumed optics; say so where it is used]`.
- [ ] `sim e2e`'s calibration runs the sweep and stores the found position; a test fails when the sweep is skipped or stops more than its own tolerance from the expected position.
- [ ] The twin's clock counts the sweep's time, and `TIMES.md` or the page that quotes the calibration's minutes agrees (check 7 of `release checks` holds them).
- [ ] The playground still starts and calibrates (`demo`'s browser tests); if the sweep cannot run there within the page's budget, the finding says why and `demo/play/README.md` lists it under what is not real.
- [ ] `sim e2e`, `sim twin`, `sim pi parity`, `demo`, `board` and what else starts pass. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- A real lens's settling time (T-0597, B-007). The reader's outline search.

Created by R-20270101-0640-synthesizer (2027-01-01) from the review note of T-0547. It holds nothing at the order point.
