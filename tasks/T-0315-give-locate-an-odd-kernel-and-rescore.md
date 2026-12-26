---
id: T-0315
title: Give `recog.locate` an odd closing kernel and re-score the scans and photos
lane: vision
phase: F1
status: claimed
priority: 3
model: opus
depends_on: [T-0282]
needs: none
outputs: [software/recognition/, lanes/vision/findings/T-0315.md]
claimed_by: R-20261226-0405-worker-T-0315
---

## Goal

`recog.locate` closes its mask with a kernel that is even for about half of picture sizes, which puts the outline 2 px right and
down. T-0282 fixed it for the station only (`locate_on_difference` passes an odd one). Identification without a calibration still
carries the shift.

## Context

- `lanes/vision/findings/T-0282.md` ("What changed", "Proposed next tasks"); `software/recognition/recog.py` `locate`'s `k`
- `.github/workflows/vision-index.yml`, action `score` (1,500 photos against the stored index)

## Acceptance criteria

- [ ] `locate`'s default kernel is odd for every picture size, with a test on `locate` itself that fails on today's code.
- [ ] The `score` action is run before and after through GitHub Actions; the finding gives both figures with run addresses. If the
      odd kernel scores worse, keep today's and say so.
- [ ] CI is green on the pull request; evidence tags on every number that matters; finding written with Impacts, Proposed next
      tasks and Judgment calls.

## Out of scope

- The station's way of finding the card (T-0282)

Created by R-20261222-1011-reviewer (2026-12-22) from T-0282's review.
