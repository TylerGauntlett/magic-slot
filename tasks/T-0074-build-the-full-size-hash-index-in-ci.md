---
id: T-0074
title: Build the full-size hash index in CI and report name collisions
lane: vision
phase: F1
status: todo
priority: 2
depends_on: []
needs: none
outputs: [.github/workflows/vision-index.yml, software/recognition/RESULTS.md, lanes/vision/findings/T-0074.md]
claimed_by:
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
