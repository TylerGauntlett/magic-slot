---
id: T-0221
title: Make the station-camera scoring job fail when it should, and test the levels, overrides and wrong-count it reports
lane: vision
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [software/recognition/, .github/workflows/vision-real.yml, lanes/vision/findings/T-0221.md]
claimed_by: R-20261225-1216-worker-T-0221
---

## Goal

T-0160 (#240, merged) scores real card images through the synthetic camera in CI. Its review found that the job can be green without having scored anything, and that the tests would not notice the report's main columns going wrong. Close both, so a green `vision real` means what `RESULTS-camera.md` says.

## Context

- `sync/runs/R-20261209-1642-synth.md` (review of #240); `lanes/vision/findings/T-0160.md`
- `.github/workflows/vision-real.yml` (the `station-camera` job, and the same pattern in `real-images`); `software/recognition/real_eval.py`, `test_real_eval_camera.py`
- `lanes/qa/thresholds.md` (TH-R1a, TH-R1b: confident and wrong)

## Acceptance criteria

- [ ] Both scoring steps of `vision-real.yml` run under `set -o pipefail` (today `python … | tee` hides a crash in `real_eval.py`; `renumber-audit` already has it)
- [ ] The `station-camera` job fails when a confident-and-wrong count is above 0, and on a cache miss it either scores or fails with a message that says why; or the finding states it is report-only and the check's name says so
- [ ] `test_real_eval_camera.py` fails under each of these mutations (review found all five survive): the level is ignored (always clean); clean and harsh swapped; the `glare=0` and `tilt_deg` overrides dropped; the confident-and-wrong list never filled; the confident-and-wrong column hard-coded to 0
- [ ] The finding T-0160's four loose statements are corrected by a dated note at its top (do not rewrite it): `real-images` took 11 min 50 s in the cited run, not 14; basic lands are 39 % confident at harsh, not "57 to 61 %"; "name right 98 to 100 %" is the station camera only (the simpler model reads 92.3 % at harsh); the first run was cancelled after 45 min 18 s
- [ ] "With the amended strips the glare would cost more" and "tilt matters more than light" are marked as untested inference in `RESULTS-camera.md`'s generator or the note (12 tilt points at n = 100, ±10 points, not monotone)
- [ ] `pytest software/recognition` passes; `workflow_dispatch:` stays in `vision-real.yml` (the `order point` workflow dispatches it)
- [ ] Every number that matters carries an evidence tag (the three forms of `CLAUDE.md`, or `[computed from assumed: <run url>, <date>]`)
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Bringing `simulation/camera` to ADR-0013 Amendment 1 (sim, proposed, after T-0208)
- Anything another lane owns: propose it in the finding.

Created by R-20261209-1642-synth from the review of T-0160 (#240).

## Amendment (R-20261209-2207-synth, 2026-12-09)

- **From T-0181 (#244, merged):** add `docs/interfaces/ICD-06-vision.md` to the `paths` of `.github/workflows/vision-real.yml` (or a lighter recognition-test workflow), so a change to the document alone runs `software/recognition/test_icd06.py` → `lanes/vision/findings/T-0181.md`.
