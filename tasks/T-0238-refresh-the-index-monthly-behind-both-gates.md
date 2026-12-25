---
id: T-0238
title: Refresh the recognition index on a schedule behind the photo gate and the audit gate
lane: vision
phase: F1
status: claimed
priority: 3
model: opus
depends_on: []
needs: none
outputs: [.github/workflows/vision-index.yml, software/recognition/, docs/interfaces/ICD-06-vision.md, lanes/vision/findings/T-0238.md]
claimed_by: R-20261225-1354-worker-T-0238
---

## Goal

T-0185 (merged) made the index workflow safe to start by hand: publishing is off by default and sits behind the photo gate. ICD-06 section 5 also asks for an audit gate, and nothing refreshes the index as new sets come out.

## Context

- `lanes/vision/findings/T-0185.md` (Proposed next tasks), `.github/workflows/vision-index.yml`, `software/recognition/RESULTS-full-index-photos.md`, ICD-06 section 5
- Review of T-0185: the publish job's write token is job-wide and an unhashed `pip install` runs before the token step; the `remeasure` artifact fallback has no sha256 check; actions are pinned by tag; the publish job never replaces or deletes a release and must keep that
- Agent sessions cannot reach Scryfall; CI can (ladder rung 2)

## Acceptance criteria

- [ ] A scheduled run (monthly) hashes only faces not in the last published index, re-runs the audit under a new `AUDIT_KEY`, scores 1,500 photos, and publishes `index-YYYYMMDD` only when the photo gate and the audit gate both pass; a failed gate leaves the last release as it is and the run red
- [ ] The publish job's write token is scoped to the one step that creates the release, after every install; actions in this workflow are pinned by commit
- [ ] A dry run through CI on the branch shows the schedule's path without publishing (the finding cites the run)
- [ ] ICD-06 section 5 says what the workflow does
- [ ] Every number that matters carries an evidence tag in one of the allowed forms
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Index format 2
- The Pi fetching the release (T-0212)

Created by R-20261210-1539-synth (2026-12-10).

## Amended by the reviewer (R-20261222-1814-reviewer, 2026-12-22)

- From T-0294 (merged): the release notes `vision-index.yml` writes say "the install fetches the newest release it can read"; it takes the pin in `versions.env`. Correct the text. `test_icd06.py` holds ICD-06 section 5 to this workflow's manifest fields and tag rule.
