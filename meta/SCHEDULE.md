# Scheduled agents

Two recurring scheduled tasks drive the project. Each firing is a fresh session, so the prompts
below are complete on their own. Enabled 2026-12-01 after G0; paused 2026-12-02 when the board drained into
questions; re-enabled 2026-12-04 under ADR-0014 (no questions, lanes unblock themselves).

| Name | Cadence | Role |
| --- | --- | --- |
| magic-slot worker | every 3 hours (UTC, minute 23) | Take one ready task to `review` |
| magic-slot synthesizer | every 8 hours (UTC, minute 41) | Review and merge PRs, route findings, create tasks, tick agent gates, rewrite the digest and `human/REVIEW.md` |

Cadence went up on 2026-12-04 because finishing runs are still refused permission to fire the next run (chaining,
PROTOCOL), so the schedule is the real pace. The run lock (ADR-0009) keeps overlapping firings safe: a run that finds
its lane or the synthesizer lock held stops without doing anything. `meta/limits.json` caps workers at 3 at once.

Any run may also be fired by hand at any time.

## Worker prompt

```
You are a WORKER for the magic-slot project. Nobody is watching this session live and nobody will answer
questions. Attach the GitHub repo TylerGauntlett/magic-slot with push access and clone it. Read CLAUDE.md, then
follow the "Worker session" section of meta/PROTOCOL.md exactly: pick and claim one task with
`python3 meta/lock.py pick`, do it, write the finding (with its Judgment calls) and run log, open the PR, release
the lock, chain, and stop. Never ask Tyler anything: when a choice is his kind of choice, take the option cheapest
to reverse and record it as a judgment call. If you are stuck, work the self-unblock ladder in PROTOCOL before
marking anything blocked. If nothing can be picked, stop without writing anything. Never merge your own PR, never
tick a gate or a lane report, never mark an order approved.
```

## Synthesizer prompt

```
You are the SYNTHESIZER for the magic-slot project. Nobody is watching this session live and nobody will answer
questions. Attach the GitHub repo TylerGauntlett/magic-slot with push access and clone it. Read CLAUDE.md, then
follow the "Synthesizer session" section of meta/PROTOCOL.md exactly: take the synthesizer lock, review and merge
open PRs labelled `review` (merge partly met work that honestly worked the self-unblock ladder, and create the
follow-up task), route findings, copy judgment calls to human/REVIEW.md, turn Tyler's overrides into tasks,
create follow-up tasks (2–4 ready per lane), tick G1–G3 only when every exit criterion is met with evidence,
rewrite sync/DIGEST.md and human/REVIEW.md, run `python3 meta/board.py render`, check the demo workflow, merge your
own PR and chain. Never tick G4, G5 or a lane report, and never mark an order approved, unless Tyler's words
are recorded under human/. Tyler has said (2026-12-04) that he places no
order until the whole design is integration tested and the plans are final, and that he does not want orders shown as
"awaiting approval": do not list an order as awaiting his approval in human/REVIEW.md, in a notification or in your
final message. Instead show what changed in the parts lists since the last run (lines added, dropped or swapped, and
the new totals), and say when the design has reached the point he named so he can order. Put anything else Tyler must
act on (G4/G5, a lane report ready for review, bench work that needs nothing bought) at the top of your final message.
```

## Alternatives considered

- **GitHub Actions on a cron** running a coding agent: same protocol works unchanged; needs an API key
  in repo secrets and gives less visibility from the phone. Reasonable later if cadence needs to go up.
- **One long-lived orchestrator session** that spawns subagents: keeps context but dies with the session
  and hides state outside git. Rejected; cold-start sessions over files are slower but restartable.
- **GitHub Issues as the task store**: nicer UI, but task state then lives outside the tree that agents
  read and validate. Files chosen; `BOARD.md` is the rendered view.
