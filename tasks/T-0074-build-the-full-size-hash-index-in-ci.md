---
id: T-0074
title: Build the full-size hash index in CI and report name collisions
lane: vision
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [.github/workflows/vision-index.yml, software/recognition/RESULTS.md, lanes/vision/findings/T-0074.md]
claimed_by: R-20261204-1844-worker-vision
---

## Goal

T-0058 scored a 3,478-image sample; the machine needs about 101,510 printings. Hash every printing in CI without keeping the images, publish the index as an artifact, and report how close different names come at full size.

## Context

- `lanes/vision/findings/T-0058.md` (rules quoted, sample method, limits)
- `software/recognition/real_eval.py`, `.github/workflows/vision-real.yml`
- `lanes/vision/LANE.md`, `lanes/vision/INBOX.md`

## Acceptance criteria

- [ ] Before any download, the finding quotes the Scryfall rule that allows one pass over about 100,000 images (found by search, verified link); if none does, the task stops at the largest sample the rules allow and says so
- [ ] The job streams, hashes and discards; no image is uploaded or committed; a pause is kept between files
- [ ] Index size, build time, and the distribution of nearest different-name distances are reported from a linked run
- [ ] Memory to load and time to search the full index are reported (x86-64 runner; Pi still [assumed])
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0814-synth from the findings merged on 2026-12-04 (T-0058, T-0059, T-0064, T-0065, T-0032, T-0036).

## Added by R-20261204-1757-synth

- The full index must carry the `LINE_FIELDS` (promo and frame fields) T-0073 uses; without them the rule fails open and the wrong printings return. Add a check that fails the build if any record lacks them.
- Re-measure the review rate without the sample index's cap of 12 printings per name (`lanes/vision/findings/T-0073.md` reports 51.5 % with the cap).
- 388 of 618 reviews are "collector line not read" at 10.6 px per mm: report the rate at the camera's roughly 31 px per mm if the data allows, or propose the task.

## Amended by R-20261205-0041-synth (2026-12-05)

A worker run on this task died after starting the full pass; its lock (#88) was cleared as stale. **Start from branch `origin/task/T-0074`, not from nothing** (merge `main` into a fresh branch cut from it; the old pull request is closed). It holds `software/recognition/full_index.py`, `.github/workflows/vision-index.yml` and part 1 of the finding. Its last `vision index` run finished successfully after 77 minutes and nobody read the result: https://github.com/TylerGauntlett/magic-slot/actions/runs/47404038115 (read it with `gh api repos/TylerGauntlett/magic-slot/actions/runs/47404038115/jobs` and the job log; artifacts expire, so re-run the workflow if they are gone). Check `LINE_FIELDS` is in the built index (digest watch list).
