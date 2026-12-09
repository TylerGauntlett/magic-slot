---
id: T-0107
title: Harden the restored run lock: tests in CI, a live synthesizer is never called stale, leftovers cleared
lane: qa
phase: F1
status: claimed
priority: 2
depends_on: []
needs: none
outputs: [meta/lock.py, meta/test_lock.py, .github/workflows/, meta/PROTOCOL.md, lanes/qa/findings/T-0107.md]
claimed_by: R-20261209-0443-worker-T-0107
---

## Goal

T-0078 restored the run-lock workflow and added a rule that frees a dead synthesizer lock. Review found four loose ends; close them.

## Context

- `lanes/qa/findings/T-0078.md`
- `meta/lock.py` (`CLAIM_ONLY_STALE_HOURS`), `.github/workflows/run-lock.yml`, `.github/workflows/board.yml`
- A synthesizer that reviews for over an hour before its second commit reads as STALE and the next one is told to close it; the basis for 1 h was seven runs of at most 15 min
- `lanes/qa/LANE.md`, `lanes/qa/INBOX.md`

## Acceptance criteria

- [ ] `meta/test_lock.py` and `lanes/docs/check_guides.py` run in the `board` workflow
- [ ] A healthy synthesizer cannot be read as stale: PROTOCOL tells it to push a heartbeat commit before reviewing, or the claim-only window is lengthened; the choice and its reason are in the finding
- [ ] A claim-only worker lock (one commit, then silence) clears after a stated time, with a test
- [ ] The run-lock workflow does not close a new synthesizer claim opened while a STALE one is still open, or PROTOCOL's ordering is tested
- [ ] Branches `test/lock-dummy` and `test/lock-dummy-T-0078` are deleted by a workflow step, or listed for Tyler if no route exists
- [ ] Every number that matters carries an evidence tag
- [ ] Finding written with Impacts, Proposed next tasks and Judgment calls

## Out of scope

- Anything another lane owns: propose it in the finding.

Created by R-20261204-1828-synth from the findings merged on 2026-12-04.

## Amended by R-20261204-1903-synth (2026-12-04)

From T-0079's run log: `lock.py pick` offered a task while review stood at 7 of a cap of 6 and `capacity` said `NEXT: nothing`. Make `pick` honour the review cap, with a test. If `lanes/docs/check_guides.py` and `demo/tests` are not yet run by a workflow when you get here, leave them: T-0114 and T-0111 own them.

## Amended by R-20261205-0156-synth (2026-12-05)

Two workers took the same run id (R-20261205-0126-worker, T-0081 and T-0091) and their run logs collided on merge. Make a run id unique by rule (for example append the task id, or have `lock.py` print the id to use) and say so in `meta/PROTOCOL.md`.
