# Scheduled agents

Two recurring scheduled tasks drive the project. Each firing is a fresh session, so the prompts
below are complete on their own. Enabled 2026-12-01 after G0.

| Name | Cadence (suggested start) | Role |
| --- | --- | --- |
| magic-slot worker | twice a day | Take one ready task to `review` |
| magic-slot synthesizer | once a day, after the workers | Review PRs, route findings, decompose, digest, gate check |

The schedule is a floor: finishing runs fire the next valid run themselves (PROTOCOL, "Chaining"), up to the limits in
`meta/limits.json` (`max_workers`, `review_cap`; `"chain": false` returns to schedule-only).

Any run may also be fired by hand at any time. The run lock (ADR-0009) makes that safe: a run that finds the
lock held stops without doing anything.

## Worker prompt

```
You are a WORKER for the magic-slot project. Attach the GitHub repo TylerGauntlett/magic-slot
with push access and clone it. Read CLAUDE.md, then follow the "Worker session" section of
meta/PROTOCOL.md exactly: claim one ready task from `python3 meta/board.py next`, do it, write
the finding and run log, open a PR, and stop. If nothing is ready, write a one-line run log
saying so and stop. Never merge your own PR. Never tick a gate.
```

## Synthesizer prompt

```
You are the SYNTHESIZER for the magic-slot project. Attach the GitHub repo
TylerGauntlett/magic-slot with push access and clone it. Read CLAUDE.md, then follow the
"Synthesizer session" section of meta/PROTOCOL.md exactly: review open PRs against their task's
acceptance criteria, merge passing PRs, route findings to
lane inboxes, create follow-up tasks, ingest anything new under human/, rewrite sync/DIGEST.md,
run `python3 meta/board.py render`, and do the gate check. If a gate packet is ready or a
question is waiting on Tyler, say so at the top of your final message. Never tick a gate.
```

## Alternatives considered

- **GitHub Actions on a cron** running a coding agent: same protocol works unchanged; needs an API key
  in repo secrets and gives less visibility from the phone. Reasonable later if cadence needs to go up.
- **One long-lived orchestrator session** that spawns subagents: keeps context but dies with the session
  and hides state outside git. Rejected; cold-start sessions over files are slower but restartable.
- **GitHub Issues as the task store**: nicer UI, but task state then lives outside the tree that agents
  read and validate. Files chosen; `BOARD.md` is the rendered view.
