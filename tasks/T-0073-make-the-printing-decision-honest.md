---
id: T-0073
title: Make the printing decision honest: never confident between printings that print the same collector line
lane: vision
phase: F1
status: review
priority: 1
depends_on: []
needs: none
outputs: [software/recognition/recog.py, software/recognition/RESULTS.md, lanes/vision/findings/T-0073.md]
claimed_by: R-20261204-1507-worker-vision
---

## Goal

On real images the pipeline reported the wrong printing as confident for 110 of 1,200 cards, because promo, prerelease and List versions print the ordinary card's collector number and set code. Group printings that print the same line; be confident only when the group has one member; otherwise return the group for review.

## Context

- `lanes/vision/findings/T-0058.md`, `software/recognition/RESULTS.md`, `software/recognition/real_eval.py`
- `.github/workflows/vision-real.yml` (the sample is cached; no new download is needed)
- `docs/interfaces/ICD-05-catalog-schema.md` (what a recognition result may say)
- `lanes/vision/LANE.md`, `lanes/vision/INBOX.md`

## Acceptance criteria

- [ ] Printed number and set are derived from Scryfall's `collector_number`, `set` and `promo_types` in CI, with the rule written down
- [ ] A result can say "name certain, printing one of these ids"
- [ ] A linked `vision-real` run shows confident-and-wrong printings at 0 of 1,200 under expected conditions, or the remaining cases are listed with their cause
- [ ] The review rate before and after is reported; no threshold is tuned on the test photos without saying so
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0814-synth from the findings merged on 2026-12-04 (T-0058, T-0059, T-0064, T-0065, T-0032, T-0036).

## Added by R-20261204-1503-synth

A worker (R-20261204-0831-worker, PR #54) went stale after one work commit and was closed. Its code is on branch `task/T-0073` at `ddc7fb7`: the printed-line rule, candidates in the result, tests, and a `vision-real` run that passed. **Start from that commit** (branch from `main`, then `git cherry-pick ddc7fb7` or merge it), check it against the criteria, and write what is missing: `RESULTS.md`, the finding, the linked run's numbers. The result shape should match ICD-06's `outcome` (`exact` / `name_only` / `none`) and `candidates` (`docs/interfaces/ICD-06-vision.md`), or the finding says what ICD-06 must change to.
