# Operating protocol

The project builds itself through short, stateless agent sessions. State lives in git, not in
any agent's memory. Three roles; a session plays exactly one.

```
            ┌────────────┐  findings, PRs   ┌──────────────┐  digest, new tasks
 tasks ───▶ │   WORKER   │ ───────────────▶ │ SYNTHESIZER  │ ───────────────▶ tasks
            └────────────┘                  └──────────────┘
                  ▲   bench requests / questions     │ gate packets
                  │                                  ▼
            ┌──────────────────────────────────────────────┐
            │  HUMAN (Tyler): gates, purchases, bench work │
            └──────────────────────────────────────────────┘
```

## Task lifecycle

`todo → claimed → review → done`, with side states `blocked`, `rework`, `dropped`.

A task is **ready** (computed by `board.py`, never stored) when: status is `todo` or `rework`,
every `depends_on` task is `done`, `needs` is `none`, and the gate before its phase is ticked.

## Worker session

1. `git pull`. Read `sync/DIGEST.md`.
2. `python3 meta/board.py next` → take the first task (or the lane you were told to work).
3. **Claim**: set `status: claimed`, `claimed_by: <run-id>`; commit to `main` and push *before* working.
   If the push is rejected, pull and pick again — someone else claimed first.
   Run id format: `R-YYYYMMDD-HHMM-worker`.
4. Read the task, its lane's `LANE.md` and `INBOX.md`, and every file linked in the task's Context.
5. Do the work on branch `task/<id>`. Produce the files listed in `outputs`.
6. Write a finding: `lanes/<lane>/findings/<id>.md` from `meta/templates/finding.md`. This is how
   other lanes learn what you learned — fill in **Impacts** and **Proposed next tasks** honestly.
7. Check your own work against every acceptance criterion. Run code; open generated files; check arithmetic.
8. Set `status: review`. Write `sync/runs/<run-id>.md` (5–10 lines: what, result, anything surprising).
9. Push the branch and open a PR. Title: `T-0012: <title>`.
10. Stop. Do not start a second task.

If you get stuck: set `status: blocked`, set `needs:` to `human:Q-xxx` (add the question to
`human/INBOX.md`) or `bench:B-xxx` (write the bench request), record why in the task, and still
write the run log.

## Synthesizer session (also the reviewer)

The synthesizer did not produce the work, so it reviews with fresh eyes.

1. **Review each open PR** against the task's acceptance criteria and the hard rules in `CLAUDE.md`.
   - Pass → merge, set task `done`. If it changed requirements or architecture, note it in `human/INBOX.md`.
   - Fail → comment with the specific failed criteria, set task `rework`.
   - Never merge a PR that ticks a gate or marks an order approved unless Tyler's approval is recorded in `human/`.
2. **Route findings**: for each new finding, append one line per impacted lane to that lane's
   `INBOX.md` (`- from T-0012: <impact> → see <path>`).
3. **Decompose**: turn accepted "Proposed next tasks" into task files. Split anything larger than one session.
   Reject or merge duplicates. Keep the ready queue at 3–8 tasks; do not flood it.
4. **Reconcile**: look for contradictions between lanes (two lanes assuming different dimensions,
   voltages, API shapes). Open a `sys` task or draft an ADR for each.
5. **Ingest human input**: new bench results in `human/bench/`, answers in `human/INBOX.md`,
   ticked gates. Unblock tasks whose `needs` are now satisfied.
6. **Rewrite `sync/DIGEST.md`** (replace, don't append — it must stay under ~150 lines) and run
   `python3 meta/board.py render`.
7. **Lane records**: if a merged PR changes a headline decision in an approved record, reopen the record as above.
   A lane with all tasks done but an unticked record is reported in the digest as "awaiting record approval", not done.
8. **Gate check**: if every exit criterion of the current phase in `meta/PHASES.md` is met, write the
   gate packet into `human/INBOX.md` and stop creating tasks for the next phase until the gate is ticked.
9. Stale claims: a task `claimed` for more than 48 h with no PR goes back to `todo`.

## Human-assist session

An interactive chat with Tyler. Typical jobs: record bench results he reports, record decisions,
tick gates on his say-so, explain the digest. Same file conventions as above.

## Sharing knowledge between lanes

| Mechanism | Use for |
| --- | --- |
| Finding (`lanes/<lane>/findings/`) | What a task learned, with evidence |
| Lane `INBOX.md` | Things other lanes found that affect this lane |
| ADR (`docs/decisions/`) | A choice that constrains more than one lane |
| ICD (`docs/interfaces/`) | The contract at a boundary between two lanes; frozen at G2 |
| `sync/DIGEST.md` | The one page that tells a cold agent where everything stands |

When two lanes disagree, the ICD wins; if there is no ICD yet, raise it to `sys`.

## Two tiers of decision

| Tier | Example | Where | Who approves |
| --- | --- | --- | --- |
| **Lane architecture record** — the headline design of a lane | The final printed housing: its form, footprint, how the wall grows | `lanes/<lane>/RECORD.md` | Tyler, ticked in `human/GATES.md` |
| **Incremental decision** — detail inside an approved headline | How two housing pieces connect; clearances; screw sizes | ADR in `docs/decisions/` or a finding | The synthesizer, on review |

- Work does not wait for record approval. Lanes keep making incremental decisions; the record is what must be
  approved before the lane is **complete** (its `release/MANIFEST.md` rows cannot be marked done without it).
- Records are first proposed at G1 and stay live. If later work changes a headline decision, set the record back
  to `Proposed`, say what changed and why at the top, and add it to `human/INBOX.md`; the tick in `GATES.md` is removed.
- Test for which tier: would Tyler notice the difference when looking at, paying for, building or using the
  machine? If yes, it belongs in the record. If only another agent would notice, it is incremental.
- Each record lists what is free to change and what would need re-approval, so the boundary is explicit per lane.

## Sizing and quality rules

- A task has one deliverable and fits one session. Research tasks end in a recommendation, not a survey.
- Prefer the boring option: parts and software with wide documentation and many working examples.
- Every `release/` asset must be reproducible from source in this repo (CAD from code, config from templates).
- Write for the final reader: a reasonably technical person who has never seen this project.
