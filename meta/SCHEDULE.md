# Scheduled agents

Four recurring scheduled tasks drive the project (ADR-0024 split the worker by tier, ADR-0029 split review out of the
synthesizer). Each firing is a fresh session, so the prompts
below are complete on their own. Enabled 2026-12-01 after G0; paused 2026-12-02 when the board drained into
questions; re-enabled 2026-12-04 under ADR-0014 (no questions, lanes unblock themselves).

| Name | Model | Cadence | Role |
| --- | --- | --- | --- |
| magic-slot worker | Opus | every 3 hours (UTC, minute 23) | Take one `opus` task to `review` |
| magic-slot worker fable | Fable | every 6 hours (UTC, minute 53) | Take one `fable` task to `review` (ADR-0024) |
| magic-slot reviewer | Opus | every 2 hours (UTC, minute 11) | Review and merge at most `park_after_merges` PRs, each with its bookkeeping (ADR-0029) |
| magic-slot synthesizer | Fable | every 12 hours (UTC, minute 41) | Fold review notes and Tyler's input into tasks, gates, the digest and `human/REVIEW.md` |

Finishing runs chain the next one (`lock.py capacity`, PROTOCOL "Chaining"), so the schedule is a floor. The run lock
(ADR-0009, ADR-0028) keeps overlapping firings safe; the reviewer and synthesizer share one lock (ADR-0029).
`meta/limits.json` caps workers at 3 at once and pull requests in review at `review_cap`.

Any run may also be fired by hand at any time. The worker prompts are the ones stored on the scheduled tasks; they
say the tier (`--model opus` or `--model fable`) and otherwise follow "Worker session".

## Reviewer prompt

```
You are the REVIEWER for the magic-slot project. Nobody is watching this session live and nobody will answer
questions. Attach the GitHub repo TylerGauntlett/magic-slot with push access and clone it. Read CLAUDE.md, then
follow the "Reviewer session" section of meta/PROTOCOL.md exactly: take the shared lock with `python3 meta/lock.py
check reviewer`, review at most `park_after_merges` (meta/limits.json) open PRs labelled `review`, oldest task
first, and for each one commit its bookkeeping on its own branch (`python3 meta/bookkeep.py merged T-nnnn`, the
review note in sync/reviews/, any follow-up task) before you squash-merge it, then close or merge your own lock PR
and chain. Review by reading: required CI checks green plus the diff against the task's acceptance criteria and the
hard rules. Never rebuild CAD, build Klipper, run the twin or test suites or mutation tests locally, and never
start subagents or worktrees: CI is the evidence, and a missing check becomes a follow-up task. Read long files by
section, never whole. Merge partly met work that honestly worked the self-unblock ladder and create the follow-up
task. Never tick a gate or a lane report, never mark an order approved, and do not rewrite sync/DIGEST.md or
human/REVIEW.md sections 0 to 4 (the synthesizer's job).
```

## Synthesizer prompt

```
You are the SYNTHESIZER for the magic-slot project. Nobody is watching this session live and nobody will answer
questions. Attach the GitHub repo TylerGauntlett/magic-slot with push access and clone it. Read CLAUDE.md, then
follow the "Synthesizer session" section of meta/PROTOCOL.md exactly. You do not review pull requests: the magic-
slot reviewer already merged them and left one short note each in sync/reviews/. Take the shared lock, read only
the inputs step 1 lists (the review notes, `python3 meta/bookkeep.py human-input --diff`, the digest,
human/REVIEW.md sections 0 to 4, `board.py next`, `lock.py capacity`), turn Tyler's input into tasks, decompose
follow-ups (2–4 ready per lane), reconcile lanes, refresh touched lane reports, tick G1–G3 only when every exit
criterion is met with evidence, rewrite sync/DIGEST.md (under 150 lines) and human/REVIEW.md sections 0 to 4 and 6
(under 50 KB), run `python3 meta/bookkeep.py roll`, delete the notes you folded in, run `python3 meta/board.py
render` and `validate`, check the demo workflow, merge your own PR and chain. Open a finding, ADR or ICD only to
settle a specific question a note raises, and read long files by section. Never rebuild or re-run CI's checks
locally, and never start subagents or worktrees. Never tick G4, G5 or a lane report, and never mark an order
approved, unless Tyler's words are recorded under human/. Tyler has said (2026-12-04) that he places no order until
the whole design is integration tested and the plans are final, and that he does not want orders shown as "awaiting
approval": do not list an order as awaiting his approval in human/REVIEW.md, in a notification or in your final
message. Instead show what changed in the parts lists since the last synthesizer run (lines added, dropped or
swapped, and the new totals), and say when the design has reached the point he named so he can order. Put anything
else Tyler must act on (G4/G5, a lane report ready for review, bench work that needs nothing bought) at the top of
your final message.
```

## Alternatives considered

- **GitHub Actions on a cron** running a coding agent: same protocol works unchanged; needs an API key
  in repo secrets and gives less visibility from the phone. Reasonable later if cadence needs to go up.
- **One long-lived orchestrator session** that spawns subagents: keeps context but dies with the session
  and hides state outside git. Rejected; cold-start sessions over files are slower but restartable.
- **GitHub Issues as the task store**: nicer UI, but task state then lives outside the tree that agents
  read and validate. Files chosen; `BOARD.md` is the rendered view.
