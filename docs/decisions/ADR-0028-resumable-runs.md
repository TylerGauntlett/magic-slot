# ADR-0028: Resumable runs — a dead run is orphaned and adopted, not closed

Status: Accepted (Tyler asked for it directly, 2026-12-09: "this should be able to gracefully fail … and pick back up on the next run")
Lanes affected: all (meta)
Tier: incremental. Changes how runs take, keep and hand over the run lock (ADR-0009, ADR-0010); no headline design changes.

## Context

Runs die mid-task when Claude usage caps or session timeouts hit, and the next runs are often capped too. Until now a
dead run's pull request held its lane until a synthesizer noticed it, and was then closed with its work in it:

- 46 of 231 pull requests were closed unmerged; about 30 of them never got past their claim commit, so the dead run's
  work was never pushed, and about a dozen carried 165–983 changed lines that were dropped [measured: GitHub API, PRs
  #6–#231, 2026-12-09; the count includes PRs closed in review, not split out].
- T-0061, T-0088 and T-0094 each died twice [measured: same listing]: retrying the whole task repeats the death.
- Three dead runs held the board for 65 h on 2026-12-06, because only a synthesizer could clear a stale lock (T-0211).

## Options

| Option | For | Against | Cost |
| --- | --- | --- | --- |
| Keep closing stale locks (before) | Simple | Work lost; lanes stall until a synthesizer runs | — |
| Shorter stale windows only | One-line change | Still loses work; risks killing live runs | Low |
| **Orphan → adopt, with checkpoints, a sweep on Actions, parking and a split rule** | Nothing pushed is lost; locks free themselves while capped; repeat deaths stop | More lock commands; runs must push often | Medium, all in `meta/` |

## Decision

1. **Checkpoint.** Runs push within 15 min of claiming, after every acceptance criterion and at least every 30 min,
   each time rewriting the **Resume block** at the top of the run log (done / in flight / next / decided).
2. **A stale lock holds nothing** (either role), in `lock.py` and the run-lock workflow.
3. **Orphan, don't close.** `.github/workflows/lock-sweep.yml` (every 30 min, on Actions so it runs while Claude is
   capped) relabels stale locks `orphaned`. An orphan keeps its branch and still names its task.
   *[2026-12-28, T-0470: it runs **every few hours**. The cron line asks for 30 min and GitHub skips most: median gap 6.5 h, longest
   21 h over 61 runs (T-0457). The decision stands, because a stale lock holds nothing before it is relabelled (point 2).]*
4. **Adopt.** `pick` offers an orphan as `resume=#N` before any fresh task in its lane, and `check synthesizer` says
   `adopt #N`. `lock.py adopt` relabels the PR and records the new holder; the run carries on from the branch.
5. **Fence.** Each claim records `lock-holder: <run-id>` on its PR. `mine … --run <id>` fails for any run that is not
   the recorded holder, and a relabelled PR fails `mine` outright, so a passed-over run cannot come back by pushing.
6. **Park.** Past `park_after_min` (90) a run finishes its step, pushes, and parks itself (`lock.py park`), which is an
   orphaning on purpose: the next run resumes at once.
7. **Split.** A task orphaned `split_after_orphans` (2) times is offered with `split=yes`: the next run keeps the
   branch's work, finishes the smallest standalone piece and writes the rest as child tasks.

## Consequences

- An orphan blocks fresh tasks in its lane, even for the other worker tier (ADR-0024), so a lane can wait for a run of
  the orphan's tier. The synthesizer fires that tier if an orphan sits more than a day.
- A run that does not checkpoint still loses its unpushed work; the protocol, not the code, enforces checkpoints.
- Claims made before this ADR carry no holder comment; `mine --run` lets them pass, so they are fenced only by labels.
- `park_after_min` is a guess [assumed]: healthy runs took up to 225 min to their second push before the heartbeat rule
  [measured: lock.py comment, T-0107]. Revisit once run logs show how long parked-and-resumed tasks take in total.
- Revisit if the sweep's `orphaned` relabel ever catches a live run: the windows (T-0107) would then be too short.
