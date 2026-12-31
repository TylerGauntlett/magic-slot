---
id: T-0544
title: Say whether a 2 GB Pi still holds recognition beside the screen's browser, now that the browser's size is measured in CI
lane: vision
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [lanes/vision/, lanes/qa/thresholds.md, human/bench/B-001-recognition-bench.md, lanes/vision/findings/T-0544.md]
claimed_by: R-20261231-1205-worker-T-0544
---

## Goal

ADR-0025 assumed the machine's full-screen browser takes 300 to 500 MB. T-0521 built it, and on CI's arm64 runner it takes about 510 MB. TH-R6 asks a Pi limited to 2 GB to keep 300 MB free with
Klipper running while a card is recognised. After this task the memory sum is worked again with the figure CI gives, and the page Tyler reads at B-001 says what to expect and what he does if the 2 GB case fails.

## Context

- `lanes/app/findings/T-0521.md` (how the 510 MB was read, and on what) and its Impacts (`vision`)
- `lanes/qa/thresholds.md` TH-R6 (line found with `grep -n TH-R6`); B-001 Part C, steps 13 to 20; ADR-0025 decision on memory
- The register buys the 4 GB board (S-001). This task does not change it; it says whether the 2 GB case is still worth Tyler's steps.
- CI's figure is from a runner, not a Pi: `[assumed]` for the Pi until B-001. Simulation is no evidence here; do not present the sum as a result.

## Acceptance criteria

- [ ] The sum (index and reader loaded, the service, Klipper and Moonraker, the browser at the CI figure, the system) is written with each term's evidence tag, for 2 GB and 4 GB.
- [ ] TH-R6 and B-001 steps 15 and 16 either stay as they are with the reason, or change their wording or expectation (never a pass mark loosened without a call); if the 2 GB case cannot pass on the sum, the page says so before Tyler runs it.
- [ ] ADR-0025's assumed range carries a dated note with the CI figure.
- [ ] `release checks`, `bom` (it starts on `human/bench/**`) and `board` pass. Finding with Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Making the browser smaller (app). Changing the board that is bought (bom). T-0529 edits B-001 steps 13 to 18 for the screen: merge `main` first, keep both sides.

Created by R-20261229-2135-synthesizer (2026-12-29) from the review note of T-0521 (#740).
