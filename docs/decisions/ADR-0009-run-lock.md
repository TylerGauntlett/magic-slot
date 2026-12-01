# ADR-0009: Run lock

Status: Accepted (Tyler asked for it, 2026-12-01)
Lanes affected: all (process)
Tier: incremental

## Context

Scheduled runs can outlast the interval between firings, and runs can be fired by hand. Two runs at once could
build the same task or rewrite the digest over each other. The earlier claim (a commit to `main`) also left a
finished-but-unmerged task looking ready.

## Decision

Adopt the pattern from `commander-blitz` (its ADR 0026, `autopilot-lock.yml`), adapted to two roles:

- The lock is an open pull request carrying a label: `in-progress` (worker) or `synthesizer`. One per label.
- A run claims by opening a draft PR before building, re-checks for an older claim, and re-checks before every push.
- `.github/workflows/run-lock.yml` closes a newer claim regardless of the run's instructions.
- Workers release by swapping to the `review` label, so finished work waiting for review does not block the next worker.
- Tasks named in any open PR are skipped when picking.
- Stale locks (no commit for 6 h worker, 3 h synthesizer) are flagged; only the synthesizer clears a worker's.

## Consequences

Worker concurrency is 1. Raising it later means changing the limit in the workflow and `lock.py`, and should come
with a one-per-lane rule. Unlike commander-blitz, a finished run does not fire the next one; cadence stays with
the schedule and manual firing.
