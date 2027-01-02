# Operating protocol

The project builds itself through short, stateless agent sessions. State lives in git, not in
any agent's memory. Four roles; a session plays exactly one: worker, reviewer, synthesizer, human-assist.

```
            ┌────────────┐  PRs  ┌──────────┐ merges, notes ┌─────────────┐ digest, tasks
 tasks ───▶ │   WORKER   │ ────▶ │ REVIEWER │ ────────────▶ │ SYNTHESIZER │ ─────────────▶ tasks
            └────────────┘       └──────────┘               └─────────────┘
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

## Token budget (ADR-0029)

Usage limits end runs, and every file a session reads rides along with every later tool call. So:

- Read `sync/DIGEST.md` whole; read `sync/REFERENCE.md`, a lane `INBOX.md`, ADRs and ICDs **by section**
  (`grep -n`, `sed -n 'a,bp'`), and only the sections your task names. Never `cat` a file over about 20 KB.
- Never read `human/calls/CALLS.md`, `lanes/*/INBOX-archive.md`, `sync/runs/` or other lanes' findings whole;
  `grep` them for the id you need.
- CI is the evidence. Run the checks for the files you changed; do not re-run whole suites a workflow already runs,
  and never start subagents or worktrees.
- Bookkeeping is scripted (`meta/bookkeep.py`); do not do it by hand.
- `board.py validate` fails when an always-read file passes its size limit (`meta/bookkeep.py` `LIMITS`).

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
| Synthesizer or reviewer | `synthesizer` | One at a time, shared by both roles (titles `Synthesizer run …`, `Reviewer run …`) |

Lanes run in parallel; **dependent tasks do not**. A task is ready only when everything in its `depends_on` is
merged to `main`, so work never starts on top of something still in progress or in review. A pull request's task
is the first `T-nnnn` in its title — keep titles in the form `T-0012: <title>`.
`.github/workflows/run-lock.yml` enforces all of this by closing a newer claim, whatever a run's instructions say.
It runs on `pull_request` (opened, reopened, labelled, and every push), from the pull request's merge with `main`.
Two limits: GitHub starts it only once the pull request has no merge conflict, and a branch cut before T-0078 merged
is not covered until it merges `main`. So `meta/lock.py` is the first lock and the workflow the backstop; whenever the
`run lock` check is missing or not green on your pull request, the script is the only lock. Both the script and the
workflow treat a STALE claim of either role as holding nothing (T-0107, T-0211).

- **Pick**: `python3 meta/lock.py pick` (add `--lane X` if you were told a lane). It prints the one task you may take
  and, on its second line, the run id to use; or it exits non-zero (no ready task in a free lane, the worker cap, or
  the review cap reached): then stop.
- **Claim**: push the first commit at once and open a **draft** pull request labelled `in-progress`. Then run
  `python3 meta/lock.py hold <number> <run-id>` and `python3 meta/lock.py mine <number> worker --run <run-id>`. If
  `mine` fails, another run claimed the lane or task first: close your draft with one line naming the holder, then
  `pick` once more; if that gives a different lane, claim it, otherwise stop.
- **Checkpoint, don't hoard** (ADR-0028). A run can die at any moment (a usage cap, a timeout) and whatever is not
  pushed dies with it. Push **within 15 min of claiming**, then after every acceptance criterion you finish and at
  least every 30 min, whichever comes first. Every push updates the **Resume block** at the top of your run log
  (below). Never an empty commit; half-finished files are fine on a draft branch.
- **Before every push**: `python3 meta/lock.py mine <number> <role> --run <run-id>`. If it fails (your PR was closed,
  lost its label, was orphaned, or another run adopted it), push nothing more and stop.
  Then `python3 meta/board.py validate`: it also names a left-over conflict marker (T-0584).
- **Release**: workers swap the label `in-progress` → `review` and mark the PR ready. The reviewer and the synthesizer
  merge (or close) their own PR.
- **Stale**: a lock is `STALE` after 6 h (worker) or 3 h (synthesizer) without a commit, and sooner when it never got
  past its claim commit: 2 h (worker), 1 h (synthesizer). `lock.py stale <pr> <role>` gives the verdict for one pull
  request. A STALE lock holds nothing: no lane, no task slot, no worker place, not the synthesizer lock.
- **Orphaned**: every few hours (its cron line asks for 30 min; GitHub skips most) `.github/workflows/lock-sweep.yml` relabels STALE locks `orphaned`, and closes orphans
  whose task is finished on `main` (and older synthesizer orphans behind a newer one). It runs on Actions, so it keeps
  freeing locks while every Claude run is capped. An orphan keeps its branch and still names its task, so nobody
  starts that task over: `pick` offers it as `resume=#N` before any fresh task in its lane.
- **Park** (stop on purpose): past `park_after_min` minutes of work (`meta/limits.json`), finish the step you are on,
  push with the Resume block filled in, run `python3 meta/lock.py park <number> <role> <run-id> "<why>"`, chain, and
  stop. Do the same as soon as anything tells you the session is about to end. A parked run loses nothing.
- **No coming back**: a lock that was orphaned, parked or passed over fails `mine` from then on, and once another run
  adopts it the recorded holder changes, so the old run fails `mine --run` too. A slow run that wakes up after it was
  passed over pushes nothing and stops.
- If GitHub cannot be reached, treat the lock as held.

### Resuming (ADR-0028)

When `pick` prints `resume=#N`, or `lock.py check synthesizer` says `adopt #N`, carry the dead run's work on instead
of starting fresh:

1. `python3 meta/lock.py adopt <N> <role> <your-run-id>`, then `python3 meta/lock.py mine <N> <role> --run <your-run-id>`.
2. Check out the pull request's branch (`git fetch origin <branch> && git checkout <branch>`); merge `main` into it if it
   is behind.
3. Read the **Resume block** of the newest run log on that branch, then the diff against `main`. Trust pushed files,
   not the old log's claims: re-run its checks.
4. Start your own run log (`sync/runs/<your-run-id>.md`) with `Resumes: #N (<old run id>)` and the Resume block, and
   carry on from "Next". Same task, same branch, same pull request; set `claimed_by` to your run id.
5. With `split=yes` the task has died at least `split_after_orphans` times (`meta/limits.json`): it is too big for one
   session. Do not try it a third time. Keep what the branch already has, finish only the smallest piece that stands on
   its own, write the rest as child tasks (`depends_on` this one where needed), and send it to review.

The **Resume block** is the first thing in every run log and is rewritten on every push:

```
## Resume
- Task: T-nnnn · PR #N · branch task/T-nnnn
- Done: <acceptance criteria met, by number, with the file that shows it>
- In flight: <what is half-written, and where>
- Next: <the very next step a cold run should take>
- Decided: <judgment calls already made, so the next run does not remake them>
```

GitHub from a session: `gh api repos/TylerGauntlett/magic-slot/pulls -f title=… -f head=… -f base=main -f body=… -F draft=true`;
labels with `gh api repos/…/issues/<n>/labels -f "labels[]=in-progress"` and `-X DELETE …/labels/in-progress`;
ready with `gh api -X POST repos/…/pulls/<n>/ccr/ready_for_review`. The GitHub tools do the same.

## Chaining: starting the next run early

The schedule is a floor, not the pace. When a run finishes it runs `python3 meta/lock.py capacity` and does what
every `NEXT:` line says (a reviewer or synthesizer line, and a worker line, may both appear), using the scheduled-task tools (load them with ToolSearch:
`select:mcp__claude-code-remote__list_triggers,mcp__claude-code-remote__fire_trigger`; find ids by name):

- `NEXT: fire worker for lanes: a (opus), b (fable)` → fire `magic-slot worker` for an `(opus)` lane and
  `magic-slot worker fable` for a `(fable)` lane (ADR-0024). A finishing **worker** fires once, for the first lane.
  A finishing **synthesizer** fires once per lane listed. Pass the lane as the firing's text: `Take a task from lane: a`.
- `NEXT: fire reviewer` → fire `magic-slot reviewer` (pull requests wait in review and the shared lock is free).
- `NEXT: fire synthesizer` → fire `magic-slot synthesizer` (enough review notes wait in `sync/reviews/`, or
  nothing else can start). From `synth_first_at_reviews` notes on it is named instead of the reviewer, whatever waits.
- `NEXT: nothing` → stop.

Run `capacity` on a fresh `main` (`git pull`): it counts the review notes in the checkout.

**A red scheduled run** (T-0457): `capacity` prints `RED SCHEDULE: …` when the newest scheduled run of a workflow on `main`
is not green, or GitHub has switched the schedule off. The **synthesizer** acts on it (step 9); a worker or reviewer
only copies the line into its run log.
**Newer card data** (T-0582): `CARD DATA: …` means a newer recognition index is published than the one the Pi installs. The
**synthesizer** acts on it too: when the line names no open task, it makes one `fw` task with
`release/firmware/versions.env` in its `outputs` and the new tag in its text (the steps: `release/firmware/README.md`,
"Moving the card data's pin"); the line then names that task until the pin has moved. `not checked` needs nobody unless
it comes back run after run. A worker or reviewer only copies the line.

Brakes: the worker cap and review cap in `meta/limits.json`, human gates, and `"chain": false` in that file, which
stops all chaining and leaves only the schedule. If the tools are unavailable, stop; the schedule covers it.

## Worker session

1. `git pull`. Read `sync/DIGEST.md`, and the bullets for your lane in `sync/REFERENCE.md`.
2. **Pick**: `python3 meta/lock.py pick --model <opus|fable>` (your scheduled task's tier; add `--lane X` if this
   firing named a lane). No task → write nothing, stop. If it prints `resume=#N`, follow "Resuming" above instead of
   step 3, then continue from step 4.
3. **Claim**: on branch `task/<id>`, set `status: claimed`, `claimed_by: <run-id>` (the id `pick` printed:
   `R-YYYYMMDD-HHMM-worker-T-nnnn`; the task id keeps two workers starting in the same minute apart),
   commit, push, and open a draft PR titled `T-0012: <title>` labelled `in-progress`. Record and confirm it with
   `lock.py hold` and `lock.py mine … --run <run-id>`. Never push to `main` directly. Within 15 min, push
   `sync/runs/<run-id>.md` with its Resume block. Note the time: past `park_after_min`, park (see "The run lock").
4. Stay inside your task's `outputs` and your lane's folder. Other workers are running in other lanes right now;
   if you need a change in another lane's files, propose it in your finding instead of making it.
   One exception (C-2118): a pull request that moves `home_overtravel.py`, `cover_sensor.py` or `section_check.py` edits the
   figures on `human/bench/B-002-pick-rig.md` and `lanes/qa/thresholds.md` itself; check 7 of `release checks` names the page and both.
5. Read the task, its lane's `LANE.md` and `INBOX.md` (the newest 60 entries; older are archived), and every file
   linked in the task's Context (by section when it is long).
6. Do the work on the branch. Checkpoint as "The run lock" says: push after each acceptance criterion and at least
   every 30 min, Resume block updated, lock check (`mine … --run`) before each push.
   Produce the files listed in `outputs`.
7. Write a finding: `lanes/<lane>/findings/<id>.md` from `meta/templates/finding.md`. This is how
   other lanes learn what you learned — fill in **Impacts**, **Proposed next tasks** and **Judgment calls** honestly.
   A judgment call is any choice you made that Tyler might have made differently (a preference, a default, a
   trade-off). State what you chose, the alternative, and what it would cost to switch later. Keep the template's
   shapes, because `meta/bookkeep.py` reads them: each impact a bullet `` - `lane`: what changes ``, each call a row
   of the four-column table. Do not number calls.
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

## Reviewer session (ADR-0029)

The reviewer did not produce the work, so it reviews with fresh eyes. It reads; it does not rebuild. Each pull
request it merges carries its own bookkeeping, so a run that dies loses at most the pull request in hand.

0. **Lock**: `python3 meta/lock.py check reviewer` (the reviewer and synthesizer share one lock); held → stop.
   `left to the synthesizer` (`synth_first_at_reviews` notes wait) → take no lock, chain as `capacity` says, stop. If it
   says `adopt #N` for a reviewer run, follow "Resuming"; for a synthesizer run, close it with one line and take the
   lock fresh. Create branch `review/<run-id>`, push the run log (Resume block listing the pull requests you will
   take: the oldest `review` ones by task id, at most `park_after_merges`), open a draft PR titled
   `Reviewer run <run-id>` labelled `synthesizer`, then `lock.py hold` and `lock.py mine … reviewer --run <run-id>`.
1. **For each pull request, in task-id order:**
   a. Merge `main` into its branch (resolve conflicts keeping both sides) and push. Read the checks of the
      new head against "Checks that must be green" below.
      Red → it fails. Pending → review the diff meanwhile, then wait for them.
   b. Review `gh api repos/…/pulls/<n>/files` (the diff) and the task's acceptance criteria and the hard rules in
      `CLAUDE.md`. Open only files the diff or the criteria name. **Never** rebuild CAD, build Klipper, run the twin,
      the suites or mutation tests locally, start subagents or create worktrees: CI is the evidence. If a criterion
      can only be judged by a check CI does not run, merge on what CI shows and propose that check as a task.
   c. **Pass**, or **partly met** because something could not be reached or measured and the ladder was honestly
      worked: on the pull request's branch run `python3 meta/bookkeep.py merged T-nnnn` (status `done`, routes the
      finding's impacts, numbers its calls into `human/calls/CALLS.md` and `human/REVIEW.md` section 5; near that page's
      size limit, shorten a finding's rows with `bookkeep.py fold T-nnnn "<about>"`, never by hand), write the
      review note `sync/reviews/T-nnnn.md` from `meta/templates/review-note.md` (under 4 KB), add any follow-up
      task files (next free id; `model` by ADR-0024), push, wait for green, squash-merge. A small fix you can make in
      a few lines (a wrong sentence, a stale table row) you make on the branch; anything larger fails it.
   d. **Fail** → comment with the specific failed criteria and close the pull request. On your own
      `review/<run-id>` branch, `python3 meta/bookkeep.py status T-nnnn rework` and write the note
      `sync/reviews/T-nnnn.md` (verdict `rework`). The next worker starts a fresh branch from the closed one.
   e. Never merge a pull request that ticks a gate or marks an order approved unless Tyler's approval is in `human/`.
   f. Update the Resume block (move it to "Done"), `lock.py mine … --run`, push.
2. **Stop after `park_after_merges` pull requests** or past `park_after_min`, whichever is first.
3. **Finish**: if your branch has changes (rework notes), merge `main` in, push, wait for `board`, squash-merge it;
   otherwise close it with one line. `git pull` on `main`, then `python3 meta/lock.py capacity` and act on every
   `NEXT:` line (see "Chaining"). Do not rewrite `sync/DIGEST.md` or `human/REVIEW.md` sections 0 to 4: that is the
   synthesizer's.

### Checks that must be green

**Every workflow GitHub started on the head must be green, except the advisory ones.** GitHub enforces none of them
(`main` has no required-check rule), so this list is the rule. Read them by workflow name, because the names on the
pull request repeat (`sim twin`, `sim camera` and `service` all show as `test`):
`gh api "repos/TylerGauntlett/magic-slot/actions/runs?head_sha=<sha>&per_page=100" --jq '.workflow_runs[]|[.name,.status,.conclusion]|@tsv'`

| Runs on | Workflow |
| --- | --- |
| Every pull request | `board`, `release checks`, `demo` (its jobs `cad / build`, `build`, `collide`, `cad-positions`) |
| Its own paths | `cad`, `sim twin`, `sim camera`, `sim-klipper`, `sim e2e`, `sim pi parity` (shows as `arm64-trixie`), `service`, `service moonraker` (about 33 min), `bench pages` (two jobs, about 25 and 18 min of 40 each), `service install`, `fw-board`, `fw-pi-install`, `vision real`, `vision index`, `bom`, `elec cables`, `guide pages` |
| Advisory | `demo`'s jobs `blueprint-diff` and `blueprint-publish` (they only draw the before/after comment); `run lock` (`lock.py` decides who holds a lane); `solidcraft` and the page readers `bom prices`, `elec board`, `elec pages`, `elec wiring`, `demo-datasheets`, `cad-camera-drawing`, `demo cdn` (they start only when their own files change, and hang on outside sites) |

- `skipped` is fine. `cancelled` is not green: re-run it (`rerun-failed-jobs`).
- `vision real` red with "Nothing was scored" is a cache miss, not the pull request's fault: when its `real-images` job has finished, re-run it (T-0221).
- A path-filtered workflow that did not start is not needed: `board` fails when a filter misses a file its tests read
  (`lanes/sys/check_trigger_paths.py`; what it cannot see is in its docstring). A pull request with a merge conflict starts none.
- `guide pages` has two jobs, both must be green: the pages' build, and `guides' own tests` (`pytest lanes/docs`, T-0370).
  A pull request that adds, removes or recounts a printed piece corrects that piece's row (and "In all") in
  `release/guide/ASSEMBLY.md`'s parts table itself, whatever its lane; the steps stay with `docs`.
- A new workflow must be green until it is listed here as advisory. `board` fails while a workflow that pull requests
  start is missing from this table: the pull request that adds the workflow adds its name.

## Synthesizer session

The synthesizer does only what needs judgment across lanes. It never reviews pull requests; the reviewer did.

0. **Lock**: `python3 meta/lock.py check synthesizer`; held → stop. If it says `adopt #N` for a synthesizer run,
   follow "Resuming"; for a reviewer run, close it with one line. Otherwise create branch `synth/<run-id>`, push
   the run log, open a draft PR titled `Synthesizer run <run-id>` labelled `synthesizer`, `lock.py hold`, `lock.py
   mine … synthesizer --run <run-id>`. Push at least every 30 min; park past `park_after_min`.
1. **Read the inputs, nothing more**: `python3 meta/bookkeep.py pending` and those notes;
   `python3 meta/bookkeep.py human-input --diff` (Tyler's edits since the last synthesizer); `sync/DIGEST.md`;
   `human/REVIEW.md` sections 0 to 4; `python3 meta/board.py next`; `python3 meta/lock.py capacity`. Open a finding,
   ADR or ICD only to settle a specific question a note raises.
2. **Ingest human input**: each override, order approval, bench result or tick becomes a `rework` or new task,
   or unblocks one. A bench verdict (`Status: passed`, `failed`, `measured`) is written only here or by a
   human-assist session (`lanes/qa/thresholds.md` section 9). Never mark an order placed or approved without his words.
3. **Decompose**: turn the notes' proposed follow-ups and the lanes' `(proposed)` inbox lines into task files.
   Reject or merge duplicates. Keep 2–4 ready tasks per lane; do not flood it. `model` by ADR-0024: `fable` only
   for lane ADRs and reports, headline changes, work that integrates three or more lanes, or rework after an Opus run
   fell short on reasoning; otherwise `opus`.
4. **Reconcile**: contradictions between lanes the notes reveal (dimensions, voltages, API shapes) → a `sys` task or
   a draft ADR each.
5. **Lane reports**: refresh the touched lanes' summaries in `lanes/<lane>/RECORD.md`. If a merged change alters a
   headline Tyler ticked, set it back to `Proposed`, untick it, and say why in `human/REVIEW.md`.
6. **Gate check**: G1–G3 are agent gates; tick one only when every exit criterion in `meta/PHASES.md` is met, with
   one line of evidence per criterion in `human/GATES.md`, then create the next phase's tasks. G4/G5 are Tyler's:
   write their packet into `human/REVIEW.md` and wait.
7. **Orders** (Tyler, 2026-12-04): never shown as "awaiting approval". `human/REVIEW.md` section 3 shows what
   changed in the parts lists since the last synthesizer (`python3 lanes/bom/build_bom.py --changes $(python3
   meta/bookkeep.py since)`) and says when the order point is reached.
8. **Rewrite** `sync/DIGEST.md` (replace, under 150 lines: state, ready queue, watch list) and `human/REVIEW.md`
   sections 0 to 4 and 6 (current state only; keep the file under 50 KB). Section 5 is the script's: write only its
   "start with …" line, then `python3 meta/bookkeep.py roll`. Update the touched bullets of `sync/REFERENCE.md`.
   `git rm sync/reviews/T-*.md` for the notes you folded in. `python3 meta/board.py render`, then
   `python3 meta/board.py validate` (it enforces the size limits).
9. **Demo**: check the `demo` workflow on `main` is green; if a merged change made the demo wrong, create a `sim` task.
   For each `RED SCHEDULE` line of `capacity`: read the run's failed job. An outside site or a cancelled run → re-run it once
   (`rerun-failed-jobs`). Anything else → a task in the lane that owns the workflow (`vision-index` vision, `demo` demo,
   `lock-sweep` sys), **with the run's number in its text**: the line then names the task, and stays until the next
   scheduled run is green. Switched off → `gh api -X PUT repos/…/actions/workflows/<file>/enable`.
   A `CARD DATA` line → as "Newer card data" under "Chaining" says.
   *Once, at the first run after 2027-01-05:* follow "The first monthly run" in `lanes/sys/findings/T-0457.md`, green or red
   or absent, then delete this sentence.
10. **Orphans**: the sweep relabels dead runs and the next run resumes them. An orphan listed in `lock.py capacity`
    for more than a day means its lane's tier never got a run: fire it.
11. **Merge your own PR** (merge `main` in, wait for `board`), `git pull`, then `python3 meta/lock.py capacity` and
    act on every `NEXT:` line.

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
| `sync/DIGEST.md` | The one page that tells a cold agent where everything stands (under 150 lines) |
| `sync/REFERENCE.md` | What is settled and built, one bullet per area; read your lane's bullets |
| `sync/reviews/` | One short note per reviewed pull request, for the synthesizer; deleted once folded in |
| `human/calls/CALLS.md` | Every judgment call, append-only (`meta/bookkeep.py`); `grep` it, never read it whole |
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
