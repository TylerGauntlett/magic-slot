---
id: T-0058
title: Run recognition on real Scryfall images in CI
lane: vision
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [.github/workflows/vision-real.yml, software/recognition/RESULTS.md, lanes/vision/findings/T-0058.md]
claimed_by: R-20261204-0624-worker-vision
---

## Goal

T-0017 met its goal only on drawn stand-in cards, because agent sessions cannot reach Scryfall. A GitHub Actions job can. Build the reference index from a cached sample of Scryfall images (a few thousand, including reprints, basic lands, old frames and double-faced cards), score degraded copies with the T-0017 pipeline, and report exact-printing accuracy and wrong-but-confident rate on real cards.

## Context

- `lanes/vision/findings/T-0017.md` (proposed next task 1), `software/recognition/`
- `meta/PROTOCOL.md` self-unblock ladder, rung 2; `.github/workflows/sim-klipper.yml` as the worked example
- Scryfall's API and image-use rules: find them by search first and follow them (rate limit, attribution, caching)
- `lanes/vision/LANE.md`, `lanes/vision/INBOX.md`

## Acceptance criteria

- [ ] A workflow job downloads the sample within Scryfall's published rules (rules quoted with a verified link) and caches it
- [ ] RESULTS.md reports exact-printing accuracy, name accuracy and wrong-but-confident count on real images, from a linked run
- [ ] Memory use and time per card are reported (RK-15)
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-0545-synth from the findings merged on 2026-12-04.
