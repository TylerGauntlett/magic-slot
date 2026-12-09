# ADR-0010: Parallel lanes and chaining

Status: Accepted (Tyler, 2026-12-01). Amends ADR-0009.
Lanes affected: all (process)
Tier: incremental

## Decision

- Workers run concurrently **across lanes**: one `in-progress` pull request per lane, at most `max_workers` (3) in total.
- **Dependent tasks are gated**: a task is ready only when its `depends_on` tasks are merged to `main`. A task already
  named in any open pull request is never picked again.
- A finishing run **starts the next valid run** without waiting for the schedule (`lock.py capacity` decides which).
- Limits live in `meta/limits.json`; `run-lock.yml` reads the cap from the default branch and enforces lane, task and cap.

## Consequences

- Throughput is bounded by the worker cap, the review cap (6 unreviewed pull requests trigger the synthesizer),
  dependencies, and human gates. `"chain": false` is the off switch.
- Parallel workers must stay inside their own task outputs and lane folder; cross-lane changes go through findings.
- Shared append-only files can conflict at merge; the synthesizer merges in order and rebases.
- Two runs fired in the same minute can pick the same lane; the newer claim is closed and that run re-picks once.

## Note 2026-12-09 (T-0211, ADR-0028): orphans come before fresh work

`lock.py capacity` lists orphaned pull requests and its `NEXT:` line marks a lane `resume` when its next run should
adopt one. An orphan blocks fresh tasks in its lane until it is resumed, finished elsewhere, or closed.
