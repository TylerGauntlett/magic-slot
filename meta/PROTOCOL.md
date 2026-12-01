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

`todo → claimed → review → done`, with side states `blocked`, `rework`, `dropped`. `claimed` and `review` exist only on the
task's branch; `main` sees `todo` until the pull request merges, which is why picking uses `lock.py busy`.

A task is **ready** (computed by `board.py`, never stored) when: status is `todo` or `rework`,
every `depends_on` task is `done`, `needs` is `none`, and the gate before its phase is ticked.

## The run lock

Runs can outlast the gap between firings, and anyone can fire a run by hand, so every run takes a lock first
(ADR-0009). The lock is an open pull request with a label: `in-progress` for workers, `synthesizer` for the
synthesizer. One of each may be open at a time. `.github/workflows/run-lock.yml` enforces it by closing a
newer claim, whatever a run's instructions say.

- **Check**: `python3 meta/lock.py check worker` (or `synthesizer`). Held → stop. The one exception: if it prints
  `STALE`, leave one comment on the holder saying it looks stuck and what it was waiting on, unless that comment
  is already there. Then stop. Only the synthesizer clears a stale worker lock.
- **Claim**: push the first commit at once and open a **draft** pull request with the lock label. Then check again
  with `python3 meta/lock.py mine <number> worker`: if an older claim exists, close your draft with one line naming
  the holder, and stop.
- **Before every push**: `python3 meta/lock.py mine <number> <role>`. If it fails (your PR was closed, lost its
  label, or an older one appeared), push nothing more and stop.
- **Release**: workers swap the label `in-progress` → `review` and mark the PR ready. The synthesizer merges its own PR.
- If GitHub cannot be reached, treat the lock as held.

GitHub from a session: `gh api repos/TylerGauntlett/magic-slot/pulls -f title=… -f head=… -f base=main -f body=… -F draft=true`;
labels with `gh api repos/…/issues/<n>/labels -f "labels[]=in-progress"` and `-X DELETE …/labels/in-progress`;
ready with `gh api -X POST repos/…/pulls/<n>/ccr/ready_for_review`. The GitHub tools do the same.

## Worker session

1. `git pull`. Read `sync/DIGEST.md`.
2. **Lock check**: `python3 meta/lock.py check worker`. Held → write nothing, stop.
3. **Pick**: `python3 meta/board.py next --skip "$(python3 meta/lock.py busy)"` → take the first task. `busy` lists
   tasks already named in an open pull request (in progress or awaiting review), so nothing is built twice.
   Nothing ready → stop.
4. **Claim**: on branch `task/<id>`, set `status: claimed`, `claimed_by: <run-id>` (format `R-YYYYMMDD-HHMM-worker`),
   commit, push, and open a draft PR titled `T-0012: <title>` labelled `in-progress`. Confirm with `lock.py mine`.
   Never push to `main` directly.
5. Read the task, its lane's `LANE.md` and `INBOX.md`, and every file linked in the task's Context.
6. Do the work on the branch, pushing as you go so the commits show the run is alive (lock check before each push).
   Produce the files listed in `outputs`.
7. Write a finding: `lanes/<lane>/findings/<id>.md` from `meta/templates/finding.md`. This is how
   other lanes learn what you learned — fill in **Impacts** and **Proposed next tasks** honestly.
8. Check your own work against every acceptance criterion. Run code; open generated files; check arithmetic.
9. Set `status: review`. Write `sync/runs/<run-id>.md` (5–10 lines: what, result, anything surprising). Push.
10. **Release**: swap the label to `review`, mark the PR ready. Stop. Do not start a second task.

If you get stuck: set `status: blocked`, set `needs:` to `human:Q-xxx` (add the question to
`human/INBOX.md`) or `bench:B-xxx` (write the bench request), record why in the task, write the run log,
and release the lock the same way — a blocked task still goes to review so the synthesizer can merge the record of it.

## Synthesizer session (also the reviewer)

The synthesizer did not produce the work, so it reviews with fresh eyes.

0. **Lock**: `python3 meta/lock.py check synthesizer`; held → stop. Otherwise create branch `synth/<run-id>`, push an
   empty-run log commit, open a draft PR labelled `synthesizer`, confirm with `lock.py mine`. All bookkeeping below
   goes on this branch; merge it yourself as the last step (rebase on `main` first).
1. **Review each open PR labelled `review`** against the task's acceptance criteria and the hard rules in `CLAUDE.md`.
   Never touch a PR labelled `in-progress` except as step 9 says.
   - Pass → merge (squash), set task `done`. If it changed requirements or architecture, note it in `human/INBOX.md`.
   - Fail → comment with the specific failed criteria, set task `rework`, close the PR (the next worker starts a fresh branch from it).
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
7. **Lane records**: if a merged PR changes a headline decision in an approved record, reopen the record
   (see "Two tiers of decision"). A lane with all tasks done but an unticked record is reported in the digest as
   "awaiting record approval", not done.
8. **Gate check**: if every exit criterion of the current phase in `meta/PHASES.md` is met, write the
   gate packet into `human/INBOX.md` and stop creating tasks for the next phase until the gate is ticked.
9. **Stale worker lock**: if `lock.py check worker` prints `STALE` (no commit for 6 h), comment what was found, remove
   its `in-progress` label and close it; the task is still `todo` on `main`, so it returns to the queue by itself.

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
