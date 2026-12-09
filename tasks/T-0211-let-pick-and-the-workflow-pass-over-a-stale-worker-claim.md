---
id: T-0211
title: Let `pick` and the run-lock workflow pass over a stale worker claim, and settle the revived lock
lane: qa
phase: F1
status: review
priority: 2
model: opus
depends_on: []
needs: none
outputs: [meta/lock.py, meta/test_lock.py, meta/limits.json, .github/workflows/run-lock.yml, .github/workflows/lock-sweep.yml, .github/workflows/branch-cleanup.yml, meta/PROTOCOL.md, meta/templates/finding.md, docs/decisions/ADR-0028-resumable-runs.md, lanes/qa/findings/T-0211.md]
claimed_by: R-20261209-1428-assist
---

## Goal

T-0107 made the workflow tolerate a new synthesizer claim over a STALE one. Worker claims still hold their lane and task until a synthesizer closes them, which is how three dead runs stopped the project for 65 hours on 2026-12-06. Make a stale worker claim stop counting, and close the hole review found in the synthesizer case.

## Context

- `lanes/qa/findings/T-0107.md`; review of #214 in `sync/runs/R-20261209-0523-synth.md`
- The hole: if new synthesizer B does not close stale A and A then pushes, A reads live again and B is closed on its next push, after both ran. PROTOCOL's "close the stale one first" is still needed though T-0107's new sentence says order no longer matters
- `branch-cleanup.yml` deletes listed branches on the pull request's own run, before review (C-546 in `human/REVIEW.md`)

## Acceptance criteria

- [x] `lock.py pick`, `capacity` and `mine` treat a STALE worker claim (6 h, or 2 h on its claim commit alone) as not holding its lane, its task or a worker place; the workflow does the same through `lock.py stale`. Tests for each, with a mutation that turns them red.
- [x] A lock that went stale and was passed over cannot become live again by pushing: stated as a rule in `lock.py` (for both roles), tested.
- [x] `branch-cleanup.yml` deletes only after merge to `main`, or the finding says why running before review is kept.
- [x] PROTOCOL's lock section and step 0 agree with the code in one reading; `meta/templates/finding.md` line 3 shows the run-id form `pick` prints; ADR-0009 and ADR-0010 get a dated line each.
- [x] `python3 meta/test_lock.py` and the `board` workflow are green. Evidence tags. Finding with Impacts, Proposed next tasks and Judgment calls.

## Widened 2026-12-09 (Tyler, human-assist)

Tyler asked for runs that survive usage caps and timeouts and resume on the next run. Done in the same pull request: ADR-0028 (orphan → adopt, Resume block, lock sweep on Actions, park, split after two deaths).

## Out of scope

- Changing the windows themselves (6 h, 3 h, 2 h, 1 h).
