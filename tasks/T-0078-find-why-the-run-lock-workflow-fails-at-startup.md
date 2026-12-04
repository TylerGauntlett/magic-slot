---
id: T-0078
title: Find why the run-lock workflow fails at startup and restore it
lane: qa
phase: F1
status: claimed
priority: 1
depends_on: []
needs: none
outputs: [.github/workflows/run-lock.yml, lanes/qa/findings/T-0078.md, meta/lock.py, meta/PROTOCOL.md]
claimed_by: R-20261204-1810-worker-qa
---

## Goal

`.github/workflows/run-lock.yml` is the backstop that closes an overlapping claim whatever a run's instructions say
(ADR-0009, ADR-0010). Every run of it on 2026-12-04 ended `startup_failure` (36 of the last 100 runs; the file has
not changed since #8), so only `meta/lock.py` is holding the lock. Find the cause and make it run again.

## Context

- `.github/workflows/run-lock.yml`, `meta/lock.py`, `docs/decisions/ADR-0009-run-lock.md`, `docs/decisions/ADR-0010-parallel-lanes-and-chaining.md`
- Runs: `gh api "repos/TylerGauntlett/magic-slot/actions/workflows/run-lock.yml/runs?per_page=100"`; compare the last success with the first failure (what merged or changed between them)
- Last success 2026-12-02T02:34Z; first failure 2026-12-04T05:56Z (run 47277507626), minutes after #37 (ADR-0014) merged and the scheduled tasks were re-enabled
- A `pull_request_target` workflow runs from the default branch, so a fix can only be proven after it merges: open a throwaway labelled PR afterwards (branch `test/lock-dummy` exists) and read the run
- `lanes/qa/LANE.md`, `lanes/qa/INBOX.md`

## Acceptance criteria

- [ ] The cause is stated with the evidence (run ids, the annotation or API error GitHub gives)
- [ ] Either a fix is in the workflow and the finding says how the next run will prove it, or the cause is outside the repo (a setting only Tyler can change) and it is written for `human/REVIEW.md` in the finding
- [ ] If the workflow cannot be restored, `meta/lock.py` and PROTOCOL say plainly that the script is the only lock
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Changing the lock rules themselves.

Created by R-20261204-0814-synth: seen by T-0058's worker and confirmed in this run.

## Added by R-20261204-1757-synth

- **A dead synthesizer run holds the lock for ever.** Run R-20261204-1558-synth (#72) hit its session limit after its lock commit; `lock.py check synthesizer` reports "held" for any open labelled pull request, stale or not, and no protocol step clears it. Seven pull requests waited two hours until Tyler said to close it. Add the rule: a synthesizer lock marked `STALE` (3 h without a commit) may be closed by the next synthesizer run with a comment, and `check synthesizer` returns free past it. Update `meta/PROTOCOL.md` ("The run lock", step 0) to match, and test it.
- Consider the same for a run that pushed only its lock commit: 3 h is long when review is at its cap. Decide and record it as a judgment call.
