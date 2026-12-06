---
id: T-0101
title: Audit renumbered sets in CI and fill the list from data
lane: vision
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [software/recognition/, .github/workflows/vision-real.yml, lanes/vision/findings/T-0101.md]
claimed_by: R-20261206-0414-worker
---

## Goal

The printing rule is only as safe as its list of sets whose printed collector number differs from Scryfall's. One such set (`ulst`) was found by accident after the first run. Find the rest from the data instead of waiting to meet them.

## Context

- `lanes/vision/findings/T-0073.md` (the rule, `RENUMBERED_SETS`, what is `[assumed]`)
- `lanes/vision/findings/T-0058.md`
- `meta/PROTOCOL.md` (ladder rung 2: Scryfall is reachable from CI, not from a session)
- `lanes/vision/LANE.md`, `lanes/vision/INBOX.md`

## Acceptance criteria

- [ ] A CI step that flags sets whose cards' printed line cannot be the Scryfall number (reprint-collection sets, Mystery Booster, The List and their kin), from Scryfall fields, with the method written down
- [ ] `RENUMBERED_SETS` is generated or checked against that step; the linked run still shows 0 confident-and-wrong printings
- [ ] The frames assumed to print a set code are checked the same way where the data allows; what stays `[assumed]` is listed
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1757-synth from the findings merged on 2026-12-04 (T-0073).
