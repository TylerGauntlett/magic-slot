# Operating protocol

The project builds itself through short, stateless agent sessions. State lives in git, not in
any agent's memory. Three roles; a session plays exactly one.

```
            ┌────────────┐  findings, PRs   ┌──────────────┐  digest, new tasks
 tasks ───▶ │   WORKER   │ ───────────────▶ │ SYNTHESIZER  │ ───────────────▶ tasks
            └────────────┘                  └──────────────┘
                  ▲   bench results, overrides       │ human/REVIEW.md: demo, lane reports,
                  │                                  ▼ orders, calls he can override
            ┌──────────────────────────────────────────────┐
            │  HUMAN (Tyler): money, bench work, G4, G5,   │
            │  reviewing lane reports and the 3D demo      │
            └──────────────────────────────────────────────┘
```

**Nobody waits on Tyler (ADR-0014).** Agents make every design call themselves, record it, and keep going. Tyler
reviews results — the 3D demo, the lane reports, the calls he may want to override — on his own schedule, and is
needed only to spend money and do physical work. Neither of those stops virtual work in any lane.

## Task lifecycle

`todo → claimed → review → done`, with side states `blocked`, `rework`, `dropped`. `claimed` and `review` exist only on the
task's branch; `main` sees `todo` until the pull request merges, which is why picking uses `lock.py busy`.

A task is **ready** (computed by `board.py`, never stored) when: status is `todo` or `rework`,
every `depends_on` task is `done`, `needs` is `none`, and the gate before its phase is ticked.
Ready tasks are picked rework first, then by priority, then by id. Priority `0` is the top of the queue: Tyler's
"pick this up next" (ADR-0022). Priorities 1–3 are set by agents as before.

## The run lock

Runs can outlast the gap between firings, and anyone can fire a run at any time, so every run takes a lock first
(ADR-0009, ADR-0010). The lock is an open pull request with a label.

| Role | Label | Rule |
| --- | --- | --- |
| Worker | `in-progress` | One per **lane**, at most `max_workers` in total (`meta/limits.json`), and never a task already named in an open pull request |
| Synthesizer | `synthesizer` | One at a time |

Lanes run in parallel; **dependent tasks do not**. A task is ready only when everything in its `depends_on` is
merged to `main`, so work never starts on top of something still in progress or in review. A pull request's task
is the first `T-nnnn` in its title — keep titles in the form `T-0012: <title>`.
`.github/workflows/run-lock.yml` enforces all of this by closing a newer claim, whatever a run's instructions say.
It runs on `pull_request` (opened, reopened, labelled, and every push), from the pull request's merge with `main`.
Two limits: GitHub starts it only once the pull request has no merge conflict, and a branch cut before T-0078 merged
is not covered until it merges `main`. So `meta/lock.py` is the first lock and the workflow the backstop; whenever the
`run lock` check is missing or not green on your pull request, the script is the only lock. The workflow lets a new
synthesizer claim stand past an older one that `lock.py stale` calls STALE (T-0107), so the order in synthesizer
step 0 (close the stale lock, then claim) no longer matters for the backstop.

- **Pick**: `python3 meta/lock.py pick` (add `--lane X` if you were told a lane). It prints the one task you may take
  and, on its second line, the run id to use; or it exits non-zero (no ready task in a free lane, the worker cap, or
  the review cap reached): then stop.
- **Claim**: push the first commit at once and open a **draft** pull request labelled `in-progress`. Then run
  `python3 meta/lock.py mine <number> worker`. If it fails, another run claimed the lane or task first: close your
  draft with one line naming the holder, then `pick` once more; if that gives a different lane, claim it, otherwise stop.
- **Heartbeat**: a lock that stays on its claim commit is read as a dead run sooner than one with work on it, so a live
  run pushes a second commit **within 30 min of claiming**: a worker its run log (`sync/runs/<run-id>.md`, a line on
  what it is doing), a synthesizer its run log with the list of pull requests it will review, *before* it starts
  reviewing. After that, push at least once an hour (synthesizer) or every two hours (worker): the run log grows a
  line. Never an empty commit.
- **Before every push**: `python3 meta/lock.py mine <number> <role>`. If it fails (your PR was closed, lost its
  label, or an older one appeared), push nothing more and stop.
- **Release**: workers swap the label `in-progress` → `review` and mark the PR ready. The synthesizer merges its own PR.
- **Stale**: `lock.py capacity` marks a lock `STALE` after 6 h (worker) or 3 h (synthesizer) without a commit, and
  sooner when it never got past its claim commit: 2 h (worker), 1 h (synthesizer). `lock.py stale <pr> <role>` gives
  the verdict for one pull request. Only the synthesizer clears a stale lock, of either kind. A stale synthesizer lock
  no longer holds: `lock.py check synthesizer` reports free and names it, and the workflow does not close a new claim
  over it.
- If GitHub cannot be reached, treat the lock as held.

GitHub from a session: `gh api repos/TylerGauntlett/magic-slot/pulls -f title=… -f head=… -f base=main -f body=… -F draft=true`;
labels with `gh api repos/…/issues/<n>/labels -f "labels[]=in-progress"` and `-X DELETE …/labels/in-progress`;
ready with `gh api -X POST repos/…/pulls/<n>/ccr/ready_for_review`. The GitHub tools do the same.

## Chaining: starting the next run early

The schedule is a floor, not the pace. When a run finishes it runs `python3 meta/lock.py capacity` and does what
the `NEXT:` line says, using the scheduled-task tools (load them with ToolSearch:
`select:mcp__claude-code-remote__list_triggers,mcp__claude-code-remote__fire_trigger`; find ids by name):

- `NEXT: fire worker for lanes: a (opus), b (fable)` → fire `magic-slot worker` for an `(opus)` lane and
  `magic-slot worker fable` for a `(fable)` lane (ADR-0024). A finishing **worker** fires once, for the first lane.
  A finishing **synthesizer** fires once per lane listed. Pass the lane as the firing's text: `Take a task from lane: a`.
- `NEXT: fire synthesizer` → fire `magic-slot synthesizer` (review is backed up, or nothing can start until work is merged).
- `NEXT: nothing` → stop.

Brakes: the worker cap and review cap in `meta/limits.json`, human gates, and `"chain": false` in that file, which
stops all chaining and leaves only the schedule. If the tools are unavailable, stop; the schedule covers it.

## Worker session

1. `git pull`. Read `sync/DIGEST.md`.
2. **Pick**: `python3 meta/lock.py pick --model <opus|fable>` (your scheduled task's tier; add `--lane X` if this
   firing named a lane). No task → write nothing, stop.
3. **Claim**: on branch `task/<id>`, set `status: claimed`, `claimed_by: <run-id>` (the id `pick` printed:
   `R-YYYYMMDD-HHMM-worker-T-nnnn`; the task id keeps two workers starting in the same minute apart),
   commit, push, and open a draft PR titled `T-0012: <title>` labelled `in-progress`. Confirm with `lock.py mine`.
   Never push to `main` directly. Within 30 min, push the heartbeat: the first lines of `sync/runs/<run-id>.md`.
4. Stay inside your task's `outputs` and your lane's folder. Other workers are running in other lanes right now;
   if you need a change in another lane's files, propose it in your finding instead of making it.
5. Read the task, its lane's `LANE.md` and `INBOX.md`, and every file linked in the task's Context.
6. Do the work on the branch, pushing as you go (at least every two hours) so the commits show the run is alive
   (lock check before each push).
   Produce the files listed in `outputs`.
7. Write a finding: `lanes/<lane>/findings/<id>.md` from `meta/templates/finding.md`. This is how
   other lanes learn what you learned — fill in **Impacts**, **Proposed next tasks** and **Judgment calls** honestly.
   A judgment call is any choice you made that Tyler might have made differently (a preference, a default, a
   trade-off). State what you chose, the alternative, and what it would cost to switch later.
8. Check your own work against every acceptance criterion. Run code; open generated files; check arithmetic.
9. Set `status: review`. Write `sync/runs/<run-id>.md` (5–10 lines: what, result, anything surprising). Push.
10. **Release**: swap the label to `review`, mark the PR ready.
11. **Chain**: `python3 meta/lock.py capacity` and act on its `NEXT:` line (see "Chaining"). Then stop. Do not start a second task yourself.

### If you get stuck: the self-unblock ladder

Never stop to ask. Work down this list and use the first rung that gets the task moving:

1. **Decide.** If the blocker is a choice (a preference, a default, which of two parts), choose the option that is
   cheapest to reverse, write it under "Judgment calls" in your finding, and continue.
2. **Route around access limits.** Agent sessions cannot reach some sites (third-party GitHub repositories,
   Scryfall, some vendors). GitHub Actions runners can. Write a small workflow job that fetches or runs the thing and
   uploads or prints its result; push it on your branch and read the run's output (`gh api
   repos/TylerGauntlett/magic-slot/actions/runs`). T-0040 ran Klipper this way.
3. **Simulate across the unknown.** If a physical value is unmeasured, sweep a plausible range in the twin
   (`simulation/twin`) or a script, choose what works across the range, and name the value that would break it.
4. **Split.** Do the part that does not need the missing thing; propose a child task for the rest.
5. **Only then block**, with `needs: bench:B-xxx` (something must be printed, bought or measured; write the bench
   request) or `needs: order:O-xxx` (money). In the same run, propose the sibling task that keeps the lane moving on
   `[assumed]` values. A blocked task still goes to review so the synthesizer can merge the record of it.

`needs: human:…` is not allowed; `board.py validate` rejects it.

## Synthesizer session (also the reviewer)

The synthesizer did not produce the work, so it reviews with fresh eyes.

0. **Lock**: `python3 meta/lock.py check synthesizer`; held → stop. If it reports free past a **stale** lock, first
   comment on that pull request (what the dead run left: commits, anything worth keeping on its branch), remove its
   `synthesizer` label and close it; the workflow would otherwise close yours as the newer claim. Then create branch
   `synth/<run-id>`, push an empty-run log commit, open a draft PR labelled `synthesizer`, confirm with
   `lock.py mine`. **Before reviewing anything, push the heartbeat**: the run log naming the pull requests you will
   review. Then add a line and push at least once an hour; a review that runs past an hour on its lock commit alone
   reads as dead (#164 took 71 min to its second commit) and the next synthesizer would close it.
   All bookkeeping below goes on this branch; merge it yourself as the last step (rebase on `main` first).
1. **Review each open PR labelled `review`** against the task's acceptance criteria and the hard rules in `CLAUDE.md`.
   Do not merge while a required check (`board`, `cad`, `sim-*`, `demo`) is red.
   Merge in task-id order and rebase as needed; workers in different lanes may both have touched shared files
   (`human/INBOX.md`, `sync/runs/`). Never touch a PR labelled `in-progress` except as step 9 says.
   - Pass → merge (squash), set task `done`. If it changed requirements or architecture, note it in `human/INBOX.md`.
   - Fail → comment with the specific failed criteria, set task `rework`, close the PR (the next worker starts a fresh branch from it).
   - Partly met because something could not be reached or measured → merge if the ladder was worked honestly, set the
     task `done`, and create the follow-up task for the missing part. Do not hold a PR open for it.
   - Never merge a PR that ticks a gate or marks an order approved unless Tyler's approval is recorded in `human/`.
2. **Route findings**: for each new finding, append one line per impacted lane to that lane's
   `INBOX.md` (`- from T-0012: <impact> → see <path>`).
3. **Decompose**: turn accepted "Proposed next tasks" into task files. Split anything larger than one session.
   Reject or merge duplicates. Keep the ready queue at 3–8 tasks; do not flood it.
   Give each new task a `model` by ADR-0024: `fable` only for lane ADRs and reports, headline changes, work that
   integrates three or more lanes, or rework after an Opus run fell short on reasoning; otherwise `opus`.
4. **Reconcile**: look for contradictions between lanes (two lanes assuming different dimensions,
   voltages, API shapes). Open a `sys` task or draft an ADR for each.
5. **Ingest human input**: new bench results in `human/bench/`, order approvals and overrides in `human/REVIEW.md`,
   ticked lane reports and G4/G5. Turn each override into a `rework` or new task. Unblock tasks whose `needs` are met.
   Copy every new judgment call from merged findings into `human/REVIEW.md` → "Calls you can override".
   **A bench request's verdict** (`Status: passed`, `failed` or `measured`) is written only by the synthesizer or a
   human-assist session, never by the worker whose design is tested (`lanes/qa/thresholds.md` section 9).
   **Orders are never shown as "awaiting approval"** (Tyler, 2026-12-04): he orders once, after the whole design is
   integration tested and the plans are final. `human/REVIEW.md` section 3 lists the parts lists and what changed in
   them since the last run, and says when that point is reached. `python3 lanes/bom/build_bom.py --changes <the previous
   synthesizer's merge commit>` prints the lines added, dropped and changed and the totals (T-0119). An order is still never marked as placed or
   approved without his words under `human/`.
6. **Rewrite `sync/DIGEST.md`** (replace, don't append — it must stay under ~150 lines), **rewrite `human/REVIEW.md`**
   (same rule: one page, current state only), and run `python3 meta/board.py render`.
7. **Lane reports**: refresh each touched lane's report summary in `lanes/<lane>/RECORD.md`. If a merged PR changes a
   headline decision in a report Tyler already ticked, set it back to `Proposed`, untick it, and say why in
   `human/REVIEW.md`. A lane with all its tasks done is listed in `human/REVIEW.md` as "report ready for review".
8. **Gate check**: G1, G2 and G3 are agent gates. If every exit criterion of the current phase in `meta/PHASES.md`
   is met, tick the gate in `human/GATES.md` and write the evidence (one line per criterion, with links) under it.
   Then create the next phase's tasks. G4 and G5 are Tyler's: write their packet into `human/REVIEW.md` and wait.
   Keep the ready queue at 2–4 tasks per lane.
9. **Stale worker locks**: for each worker `lock.py capacity` marks `STALE`, comment what was found, remove its
   `in-progress` label and close it; the task is still `todo` on `main`, so it returns to the queue by itself.
10. **Demo**: check that the `demo` workflow on `main` is green and the page it published shows the current machine.
    If a merged change made the demo wrong (new geometry, a new step in the process), create a `sim` task to fix it.
11. **Merge your own PR, then chain**: `python3 meta/lock.py capacity` and act on its `NEXT:` line (see "Chaining").

## Human-assist session

An interactive chat with Tyler. Typical jobs: record bench results he reports, record overrides and order
approvals in `human/REVIEW.md`, tick G4, G5 or a lane report on his say-so, walk him through the demo or a report.
Same file conventions as above.

## Sharing knowledge between lanes

| Mechanism | Use for |
| --- | --- |
| Finding (`lanes/<lane>/findings/`) | What a task learned, with evidence |
| Lane `INBOX.md` | Things other lanes found that affect this lane |
| ADR (`docs/decisions/`) | A choice that constrains more than one lane |
| ICD (`docs/interfaces/`) | The contract at a boundary between two lanes; frozen at G2 |
| `sync/DIGEST.md` | The one page that tells a cold agent where everything stands |
| `human/REVIEW.md` | The one page that tells Tyler what to look at: demo, lane reports, orders, overrides |

When two lanes disagree, the ICD wins; if there is no ICD yet, raise it to `sys`. The full order (Tyler's decisions,
then a bench measurement, then the ICD, then the owning lane's newest ADR, then the rest), where the blueprint
stands, and what the G2 freeze covers are in ADR-0021.

## Two tiers of decision

| Tier | Example | Where | Who decides | Who reviews |
| --- | --- | --- | --- | --- |
| **Headline** — what Tyler would notice looking at, paying for, building or using the machine | The final printed housing: its form, footprint, how the wall grows | `lanes/<lane>/RECORD.md` (the lane report) | The lane's agents, on best judgement | Tyler, after the fact; his tick completes the lane |
| **Incremental** — detail inside a headline | How two housing pieces connect; clearances; screw sizes | ADR in `docs/decisions/` or a finding | The lane's agents | The synthesizer, on review |

- Work never waits for a review. A headline decision is made, recorded as a judgment call where it is a matter of
  preference, and built on. If Tyler later rejects it, that becomes rework.
- If later work changes a headline decision Tyler already ticked, set the report back to `Proposed`, say what changed
  and why at the top, and list it in `human/REVIEW.md`; the tick in `GATES.md` is removed.
- Each report lists what is free to change and what would need re-review, so the boundary is explicit per lane.

## Sizing and quality rules

- A task has one deliverable and fits one session. Research tasks end in a recommendation, not a survey.
- Prefer the boring option: parts and software with wide documentation and many working examples.
- Every `release/` asset must be reproducible from source in this repo (CAD from code, config from templates).
- Write for the final reader: a reasonably technical person who has never seen this project.
