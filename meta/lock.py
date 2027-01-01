#!/usr/bin/env python3
"""Run lock for magic-slot (ADR-0009, ADR-0010).

Workers: one open `in-progress` pull request per lane, at most `max_workers` in total, and never a
task already named in an open pull request. Synthesizer and reviewer (ADR-0029) share one lock: one open
`synthesizer` pull request, titled `Synthesizer run …` or `Reviewer run …`. Every command that takes the role
`synthesizer` also takes `reviewer`.
A pull request's task is the first T-nnnn in its title; its lane comes from that task's file.

  lock.py pick [--lane X] [--model M]  the task this run should take (exit 1 if none); prefers lane X if
                                 free; with --model, only tasks of that tier (opus or fable, ADR-0024).
                                 Refuses at the worker cap or the review cap. Its second line is the run
                                 id to use: R-YYYYMMDD-HHMM-worker-T-nnnn, unique because a task is in
                                 at most one open pull request
  lock.py mine <pr> worker       exit 0 if that PR still holds its lane's lock (run before every push)
  lock.py capacity               what could start now, and what a finishing run should fire next: one or two
                                 NEXT lines (reviewer or synthesizer, and workers). Run it on a fresh `main`:
                                 it counts the review notes in sync/reviews/ from the checkout
                                 It also prints a RED SCHEDULE line for each workflow with a schedule whose newest
                                 scheduled run on `main` failed or was cancelled, or that GitHub has switched off
                                 (T-0457); PROTOCOL, "A red scheduled run", says who acts on it
                                 And a CARD DATA line when a newer recognition index is published than the one the Pi
                                 installs, or when that could not be checked (T-0582)
  lock.py check synthesizer      exit 0 if free, 1 if held; a STALE lock counts as free, and names the
                                 pull request the new run must close before it opens its own
  lock.py check reviewer         the same lock; also exit 1 when `synth_first_at_reviews` review notes wait
                                 (meta/limits.json): the reviewer leaves the lock to the synthesizer (T-0401)
  lock.py mine <pr> synthesizer  exit 0 if that PR holds the synthesizer lock
  lock.py check worker           summary of worker locks (exit 1 if at the cap)
  lock.py busy                   task ids named in any open pull request, comma-separated
  lock.py stale <pr> <role>      exit 0 if that PR's lock is STALE, 1 if it is live (the run-lock
                                 workflow uses this, so the rule lives in one place)

Resumable runs (ADR-0028). A run that dies (usage cap, timeout) leaves its branch and pull request behind; the next
run carries on from it instead of starting over.
  lock.py hold <pr> <run-id>              record <run-id> as the holder of that PR's lock (right after claiming)
  lock.py mine <pr> <role> --run <id>     as `mine`, and also fail if another run has since taken the PR over
  lock.py adopt <pr> <role> <run-id>      take over an ORPHANED (or STALE) pull request: relabel it, record the
                                          new holder, and carry on from its branch and its run log's Resume block
  lock.py park <pr> <role> <run-id> [why] stop on purpose: label the PR `orphaned` so the next run resumes it now
  lock.py sweep                           (GitHub Actions, every few hours: its cron line asks for 30 min, GitHub skips
                                          most) relabel STALE locks `orphaned`; close orphans whose task is
                                          finished or superseded

An `orphaned` pull request holds nothing: not its lane, not a worker place, not the synthesizer lock. Its task
stays busy, so `pick` offers it as a resume (`resume=#N`) instead of a fresh claim, and no other run starts the task
over. A STALE lock is treated the same way before the sweep reaches it. A lock that was passed over cannot come
back to life by pushing: once relabelled it fails `mine`, and once adopted the old run fails `mine --run` because
the holder recorded on the PR is the new run. A task orphaned `split_after_orphans` times (meta/limits.json) is
offered with `split=yes`: the run decomposes it into child tasks instead of a third full attempt.

A lock is STALE after 6 h (worker) or 3 h (synthesizer) without a commit. A lock that never got past its
claim commit is STALE sooner: 2 h (worker), 1 h (synthesizer). Live runs push a heartbeat commit soon after
claiming and keep pushing (PROTOCOL), so only a dead run sits on one commit. The synthesizer clears stale
locks of both kinds (PROTOCOL); the run-lock workflow lets a new synthesizer claim stand past a stale one.

`.github/workflows/run-lock.yml` is the backstop and applies the same rules on GitHub. If its runs are
not green, this script is the only lock: run `mine` before every push.

Uses the GitHub REST API through `gh api` (GraphQL is not available in agent sessions).
If GitHub cannot be reached, treat every lock as held.
"""
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import board  # noqa: E402

REPO = "TylerGauntlett/magic-slot"
LIMITS = json.loads((board.ROOT / "meta" / "limits.json").read_text())
STALE_HOURS = {"in-progress": 6, "synthesizer": 3}
ORPHAN = "orphaned"
SPLIT_AFTER = LIMITS.get("split_after_orphans", 2)
HOLDER = re.compile(r"^lock-holder: (\S+)", re.M)
# A run that died straight after taking the lock (one commit on its pull request) is cleared sooner. This is
# safe only because PROTOCOL has every run push a heartbeat commit within 30 min of claiming (T-0107): before
# that rule, healthy runs took up to 71 min (synthesizer, #164) and 225 min (worker, #163) to push a second
# commit [measured: GitHub API, PRs #7-#214, 2026-12-09]. Dead claim-only workers held their lane 6 h or more
# (#53, #57, #93, #118, #208) [measured: same listing].
CLAIM_ONLY_STALE_HOURS = {"synthesizer": 1, "in-progress": 2}


def api(path):
    out = subprocess.run(["gh", "api", f"repos/{REPO}/{path}"], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"lock: cannot reach GitHub ({out.stderr.strip()}); treat the lock as HELD and stop")
    return json.loads(out.stdout)


def api_write(method, path, fields=()):
    """POST/DELETE through gh. Returns True on success; never exits (a failed relabel is reported, not fatal)."""
    cmd = ["gh", "api", "-X", method, f"repos/{REPO}/{path}"]
    for k, v in fields:
        cmd += ["-f", f"{k}={v}"]
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        print(f"lock: {method} {path} failed: {out.stderr.strip()}", file=sys.stderr)
    return out.returncode == 0


def comment(number, body):
    return api_write("POST", f"issues/{number}/comments", [("body", body)])


def relabel(number, drop, add):
    if drop:
        api_write("DELETE", f"issues/{number}/labels/{drop}")
    return api_write("POST", f"issues/{number}/labels", [("labels[]", add)])


def holder(number):
    """The run id last recorded as holding this PR's lock, or None (claims made before ADR-0028)."""
    found = None
    for c in api(f"issues/{number}/comments?per_page=100"):
        m = HOLDER.search(c.get("body") or "")
        if m:
            found = m.group(1)
    return found


def orphan_count(number):
    """How many times this PR has been orphaned (died or parked)."""
    events = api(f"issues/{number}/events?per_page=100")
    return sum(1 for e in events if e.get("event") == "labeled" and (e.get("label") or {}).get("name") == ORPHAN)


def role_label_of(pr):
    """The lock label a PR would carry: synthesizer PRs are titled 'Synthesizer run …'."""
    title = pr["title"].lower()
    return ("synthesizer" if title.startswith(("synthesizer", "reviewer")) or "synthesizer" in labels(pr)
            else "in-progress")


def pending_reviews():
    """Review notes the reviewer wrote and the synthesizer has not folded in yet (ADR-0029)."""
    return len(list((board.ROOT / "sync" / "reviews").glob("T-*.md")))


def synth_goes_first(notes):
    """So many review notes wait that the synthesizer runs next, whatever waits for review (T-0401). With three
    workers a pull request nearly always waits, so 'reviews first' alone let 30 notes pile up on 2026-12-24."""
    return notes >= LIMITS["synth_first_at_reviews"]


def open_prs():
    prs = [i for i in api("issues?state=open&per_page=100") if "pull_request" in i]
    return sorted(prs, key=lambda p: p["number"])


def labels(pr):
    return [l["name"] for l in pr["labels"]]


def task_of(pr):
    m = re.search(r"T-\d{4}", pr["title"])
    return m.group(0) if m else None


def state():
    tasks, errors = board.load()
    if errors:
        sys.exit("lock: task board is invalid; run `python3 meta/board.py validate`")
    prs = open_prs()
    for p in prs:
        p["_task"] = task_of(p)
        p["_lane"] = tasks.get(p["_task"], {}).get("lane")
    claimed = [p for p in prs if "in-progress" in labels(p)]
    # A STALE worker claim holds nothing (T-0211); it is an orphan the sweep has not relabelled yet.
    stale = [p for p in claimed if is_stale(p, "in-progress")]
    workers = [p for p in claimed if p not in stale]
    orphans = [p for p in prs if ORPHAN in labels(p) and role_label_of(p) == "in-progress"] + stale
    for p in orphans:
        p["_orphan"] = True
    busy_tasks = {t for p in prs for t in re.findall(r"T-\d{4}", p["title"])}
    state.orphans = sorted(orphans, key=lambda p: p["number"])
    return tasks, prs, workers, busy_tasks


def resumable(tasks, orphans):
    """Orphaned worker PRs whose task is still open on main, oldest first."""
    return [p for p in orphans if p["_task"] in tasks and tasks[p["_task"]]["status"] in ("todo", "rework", "claimed")]


def candidates(tasks, workers, busy_tasks, model=None, orphans=None):
    """What may start now, one per lane, best first. An orphaned PR in a free lane comes first and blocks fresh
    tasks in its lane, so its work is resumed rather than abandoned (ADR-0028). Otherwise ready tasks not already
    in a PR. With model, only tasks of that worker tier (ADR-0024)."""
    held = {p["_lane"] for p in workers}
    out, seen = [], set()
    for p in resumable(tasks, orphans or []):
        t = tasks[p["_task"]]
        if t["lane"] in held or t["lane"] in seen:
            continue
        seen.add(t["lane"])  # the lane waits for its orphan, even for a worker of the other tier
        if model and board.model_of(t) != model:
            continue
        out.append(dict(t, _resume=p["number"]))
    for t in board.ready(tasks):
        if model and board.model_of(t) != model:
            continue
        if t["id"] in busy_tasks or t["lane"] in held or t["lane"] in seen:
            continue
        seen.add(t["lane"])
        out.append(t)
    return out


def scheduled_workflows(root=None):
    """File names of the workflows in this checkout that run on a schedule."""
    folder = (root or board.ROOT) / ".github" / "workflows"
    files = [p for p in sorted(folder.glob("*")) if p.suffix in (".yml", ".yaml")]
    return [p.name for p in files if re.search(r"^\s+schedule:\s*(#.*)?$", p.read_text(), re.M)]


def try_api(path):
    """As `api`, but None when GitHub gives no answer: a broken look at the schedules must not stop a run."""
    out = subprocess.run(["gh", "api", f"repos/{REPO}/{path}"], capture_output=True, text=True)
    try:
        return json.loads(out.stdout) if out.returncode == 0 else None
    except ValueError:
        return None


def tasks_naming(run):
    """'T-0460 (todo)' for each task file that names this run's id, so that a second session makes no second task."""
    hits = []
    for p in sorted((board.ROOT / "tasks").glob("T-*.md")):
        text = p.read_text()
        if re.search(rf"\b{run}\b", text):
            status = re.search(r"^status: *(\S+)", text, re.M)
            hits.append(f"{p.name[:6]} ({status.group(1) if status else '?'})")
    return hits


def red_schedules():
    """One line per scheduled workflow that needs somebody (T-0457); none when all is well or nothing has run yet.
    Each workflow is asked for by name: the sweep's many runs would push a monthly run off a shared listing."""
    lines = []
    for name in scheduled_workflows():
        flow = try_api(f"actions/workflows/{name}")
        # The newest finished run: a run in progress must not hide the red one before it.
        runs = try_api(f"actions/workflows/{name}/runs?event=schedule&branch=main&status=completed&per_page=1")
        if flow is None or runs is None:
            lines.append(f"RED SCHEDULE: {name}: GitHub gave no answer, so its last scheduled run is unknown")
            continue
        if flow["state"] != "active":
            lines.append(f"RED SCHEDULE: {name} is switched off on GitHub ({flow['state']}): it no longer runs")
        for r in runs["workflow_runs"][:1]:
            if r["conclusion"] in ("success", "skipped", "neutral"):
                continue
            named = tasks_naming(r["id"])
            lines.append(f"RED SCHEDULE: {name} run {r['id']} of {r['created_at'][:10]} ended `{r['conclusion']}`; "
                         + ("named in " + ", ".join(named) if named else "no task names it yet"))
    return lines


def pin_tasks(tasks, tag=""):
    """'T-0571 (todo)' for each open task that may move the card data's pin: it lists versions.env, where the pin stands,
    among its outputs, and its text names INDEX_TAG, index_pin.py or the new tag."""
    hits = []
    for t in sorted(tasks.values(), key=lambda t: t["id"]):
        if t["status"] in ("done", "dropped") or "release/firmware/versions.env" not in t["outputs"]:
            continue
        text = (board.ROOT / t["_path"]).read_text()
        if any(word and word in text for word in ("INDEX_TAG", "index_pin", tag)):
            hits.append(f"{t['id']} ({t['status']})")
    return hits


def card_data_pin(tasks):
    """One line when the card data the Pi installs is not the newest published, or when nobody can tell; else none
    (T-0582). The comparison is lanes/fw/index_pin.py's own; only its way to GitHub is this script's (`gh`, signed in)."""
    try:
        sys.path.insert(0, str(board.ROOT / "lanes" / "fw"))
        import index_pin

        def get(url):
            got = try_api(url.split(f"/repos/{REPO}/", 1)[1])
            if got is None:
                raise index_pin.Unchecked("GitHub gave no answer")
            return json.dumps(got)

        res = index_pin.check(index_pin.VERSIONS.read_text(), get)
        if res["state"] == index_pin.NEWEST:
            return []
        if res["state"] == index_pin.BEHIND:
            named = pin_tasks(tasks, res["newest"])
            return [f"CARD DATA: the Pi installs {res['tag']}, and {res['newest']} is published; "
                    + ("the pin is for " + ", ".join(named) if named else "no open task moves the pin yet")]
        why = res["why"]
    except Exception as e:  # whatever breaks here, `capacity` still has to say what to fire
        why = f"{type(e).__name__}: {e}"
    return ["CARD DATA: not checked whether the pinned index is the newest: " + " ".join(why.split())]


def last_commit(number):
    """(hours since the last commit, number of commits) of a pull request."""
    commits = api(f"pulls/{number}/commits?per_page=100")
    stamp = commits[-1]["commit"]["committer"]["date"] if commits else api(f"pulls/{number}")["created_at"]
    then = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return (datetime.now(timezone.utc) - then).total_seconds() / 3600, len(commits)


def stale_after(label, commits):
    """Hours without a commit after which a lock is stale."""
    if commits <= 1 and label in CLAIM_ONLY_STALE_HOURS:
        return CLAIM_ONLY_STALE_HOURS[label]
    return STALE_HOURS[label]


def is_stale(p, label):
    idle, commits = last_commit(p["number"])
    return idle > stale_after(label, commits)


def describe(p, label):
    idle, commits = last_commit(p["number"])
    stale = " STALE" if idle > stale_after(label, commits) else ""
    lane = f" [{p.get('_lane') or '?'}]" if label == "in-progress" else ""
    return f"#{p['number']}{lane} \"{p['title']}\" (last commit {idle:.1f} h ago){stale}"


def run_id(task, now=None):
    """A worker's run id. The task id makes it unique: two workers starting in the same minute collided on
    R-20261205-0126-worker (T-0081 and T-0091), but no two open pull requests share a task."""
    now = now or datetime.now(timezone.utc)
    return f"R-{now:%Y%m%d-%H%M}-worker-{task}"


def main():
    args = sys.argv[1:]
    cmd = args[0] if args else ""
    cap = LIMITS["max_workers"]

    if cmd == "busy":
        print(",".join(sorted(state()[3])))
        return 0

    if cmd == "stale" and len(args) == 3:
        label = "in-progress" if args[2] == "worker" else "synthesizer"
        idle, commits = last_commit(int(args[1]))
        limit = stale_after(label, commits)
        verdict = "STALE" if idle > limit else "live"
        print(f"#{args[1]} {verdict}: last commit {idle:.1f} h ago, {commits} commit(s), stale after {limit} h")
        return 0 if idle > limit else 1

    if cmd == "pick":
        tasks, prs, workers, busy_tasks = state()
        if len(workers) >= cap:
            print(f"no capacity: {len(workers)} of {cap} workers running")
            return 1
        review = [p for p in prs if "review" in labels(p)]
        if len(review) >= LIMITS["review_cap"]:
            print(f"no capacity: {len(review)} pull requests await review and the cap is {LIMITS['review_cap']}")
            return 1
        model = args[args.index("--model") + 1] if "--model" in args else None
        cands = candidates(tasks, workers, busy_tasks, model, state.orphans)
        if not cands:
            print("nothing to pick: no ready task in a free lane" + (f" for model {model}" if model else ""))
            return 1
        want = args[args.index("--lane") + 1] if "--lane" in args else None
        t = next((c for c in cands if c["lane"] == want), cands[0])
        extra = ""
        if t.get("_resume"):
            extra = f" resume=#{t['_resume']}"
            if orphan_count(t["_resume"]) >= SPLIT_AFTER:
                extra += " split=yes"
        print(f"{t['id']} {t['lane']} {t['_path']} model={board.model_of(t)}{extra}")
        print(f"run id: {run_id(t['id'])}")
        if t.get("_resume"):
            print(f"resume: `lock.py adopt {t['_resume']} worker <run id>`, check out its branch, read the Resume block"
                  " of its newest run log, and carry on (PROTOCOL, \"Resuming\")")
        return 0

    if cmd == "capacity":
        tasks, prs, workers, busy_tasks = state()
        cands = candidates(tasks, workers, busy_tasks, orphans=state.orphans)[: max(0, cap - len(workers))]
        if state.orphans:
            print("orphaned (resumed before fresh work in their lane):" + "".join(
                f"\n  {describe(p, 'in-progress')}" for p in state.orphans))
        review = [p for p in prs if "review" in labels(p)]
        synth = [p for p in prs if "synthesizer" in labels(p)]
        print(f"workers running: {len(workers)} of {cap}" + "".join(f"\n  {describe(p, 'in-progress')}" for p in workers))
        live = [p for p in synth if not is_stale(p, "synthesizer")]
        synth_state = "held" if live else ("STALE" if synth else "free")
        notes = pending_reviews()
        print(f"awaiting review: {len(review)} (cap {LIMITS['review_cap']}); review notes for the synthesizer: "
              f"{notes}; synthesizer/reviewer lock: {synth_state}"
              + "".join(f"\n  {describe(p, 'synthesizer')}" for p in synth))
        for line in red_schedules() + card_data_pin(tasks):
            print(line)
        if not LIMITS["chain"]:
            print("NEXT: nothing (chaining is off in meta/limits.json)")
            return 0
        nexts = []
        # Review first: each reviewer run merges at most `park_after_merges` pull requests and chains the next.
        # But past `synth_first_at_reviews` notes the synthesizer goes first, or it would never get a turn.
        if synth_goes_first(notes):
            if not live:
                nexts.append("NEXT: fire synthesizer")
        elif review and not live:
            nexts.append("NEXT: fire reviewer")
        elif not review and notes and not live and (
                notes >= LIMITS.get("synth_after_reviews", 4) or (not cands and not workers)):
            nexts.append("NEXT: fire synthesizer")
        if cands and len(review) < LIMITS["review_cap"]:
            nexts.append("NEXT: fire worker for lanes: " + ", ".join(
                f"{c['lane']} ({board.model_of(c)})" + (" resume" if c.get("_resume") else "") for c in cands))
        print("\n".join(nexts) or ("NEXT: nothing (the reviewer or synthesizer is running)" if live else "NEXT: nothing"))
        return 0

    if cmd == "check" and args[1:] == ["worker"]:
        _, _, workers, _ = state()
        for p in workers:
            print("held: " + describe(p, "in-progress"))
        print(f"{len(workers)} of {cap} workers running")
        return 1 if len(workers) >= cap else 0

    if cmd == "check" and args[1:] in (["synthesizer"], ["reviewer"]):
        prs = open_prs()
        held = [p for p in prs if "synthesizer" in labels(p)]
        live = [p for p in held if not is_stale(p, "synthesizer")]
        if live:
            print("held by " + describe(live[0], "synthesizer"))
            return 1
        notes = pending_reviews()
        if args[1] == "reviewer" and synth_goes_first(notes):
            print(f"left to the synthesizer: {notes} review notes wait (limit {LIMITS['synth_first_at_reviews']}); take no "
                  "lock, run `lock.py capacity`, fire what it names and stop")
            return 1
        dead = sorted([p for p in held] + [p for p in prs if ORPHAN in labels(p) and role_label_of(p) == "synthesizer"],
                      key=lambda p: p["number"])
        if not dead:
            print("free: no open 'synthesizer' pull request (the reviewer and synthesizer share it)")
            return 0
        for p in dead:
            print("free: orphaned " + describe(p, "synthesizer"))
        newest = dead[-1]
        kind = "reviewer" if newest["title"].lower().startswith("reviewer") else "synthesizer"
        print(f"adopt #{newest['number']} (a {kind} run): `lock.py adopt {newest['number']} {args[1]} <run id>` and resume "
              "from its run log" + ("" if kind == args[1] else f"; it was a {kind} run, so close it with a comment "
                                    f"instead if you are not a {kind}"))
        if dead[:-1]:
            print("then close, with a comment: " + " ".join(f"#{p['number']}" for p in dead[:-1]))
        return 0

    if cmd == "mine" and len(args) in (3, 5) and (len(args) == 3 or args[3] == "--run"):
        number, role = int(args[1]), args[2]
        me_run = args[4] if len(args) == 5 else None
        label = "in-progress" if role == "worker" else "synthesizer"
        # GitHub's issue list can lag a few seconds behind a new label, so retry before giving up.
        for _ in range(4):
            tasks, prs, workers, _ = state()
            if role == "worker":
                # Your own claim may read STALE (a long step without a push); it is still yours until relabelled.
                pool = workers + [p for p in state.orphans if "in-progress" in labels(p)]
            else:
                pool = [p for p in prs if label in labels(p)]
            me = next((p for p in pool if p["number"] == number), None)
            if me:
                break
            time.sleep(5)
        if not me:
            print(f"#{number} does not hold a lock: it is closed or not labelled '{label}'")
            return 1
        older = [p for p in pool if p["number"] < number and not p.get("_orphan")]
        if role != "worker":
            # A stale older lock no longer holds (the new run should already have closed it).
            rival = next((p for p in older if not is_stale(p, "synthesizer")), None)
        else:
            # `workers` already leaves out STALE claims (T-0211); an orphan of the same task still wins, so a fresh
            # claim yields to the PR it should have adopted.
            rival = next((p for p in older if p["_lane"] == me["_lane"] or p["_task"] == me["_task"]), None)
            if not rival and len(older) >= cap:
                print(f"#{number} is over the cap of {cap} workers")
                return 1
            dup = next((p for p in prs if p["number"] < number and me["_task"] and me["_task"] in p["title"]), None)
            rival = rival or dup
        if rival:
            print(f"#{number} does not hold the lock; #{rival['number']} is older and has the same lane or task")
            return 1
        if me_run:
            h = holder(number)
            if h and h != me_run:
                print(f"#{number} was taken over by {h}; this run ({me_run}) must push nothing more and stop")
                return 1
        print(f"#{number} holds the lock" + (f" for lane {me['_lane']}" if role == "worker" else ""))
        return 0

    if cmd == "hold" and len(args) == 3:
        number, rid = int(args[1]), args[2]
        ok = comment(number, f"lock-holder: {rid}\n\nClaimed by {rid}.")
        print(f"#{number} held by {rid}" if ok else f"#{number}: could not record the holder")
        return 0 if ok else 1

    if cmd == "adopt" and len(args) == 4:
        number, role, rid = int(args[1]), args[2], args[3]
        label = "in-progress" if role == "worker" else "synthesizer"
        p = next((x for x in open_prs() if x["number"] == number), None)
        if not p:
            print(f"#{number} is not open; nothing to adopt")
            return 1
        if ORPHAN not in labels(p) and not (label in labels(p) and is_stale(p, label)):
            print(f"#{number} is neither orphaned nor STALE; it is live and not yours")
            return 1
        if ORPHAN in labels(p):
            api_write("DELETE", f"issues/{number}/labels/{ORPHAN}")
        else:
            api_write("POST", f"issues/{number}/labels", [("labels[]", ORPHAN)])  # count the death, then take it
            api_write("DELETE", f"issues/{number}/labels/{ORPHAN}")
        relabel(number, None, label)
        ok = comment(number, f"lock-holder: {rid}\n\nAdopted by {rid}: resuming from the branch and the newest run "
                              "log's Resume block (ADR-0028). Any earlier holder must push nothing more.")
        print(f"#{number} adopted by {rid}; now run `lock.py mine {number} {role} --run {rid}`" if ok
              else f"#{number}: relabelled but could not record the holder; treat as not held")
        return 0 if ok else 1

    if cmd == "park" and len(args) >= 4:
        number, role, rid = int(args[1]), args[2], args[3]
        why = " ".join(args[4:]) or "stopping before the run's budget runs out"
        label = "in-progress" if role == "worker" else "synthesizer"
        relabel(number, label, ORPHAN)
        comment(number, f"Parked by {rid}: {why}. Everything done so far is pushed; the newest run log's Resume block "
                        "says what is left. The next run adopts this pull request (ADR-0028).")
        print(f"#{number} parked; it holds nothing now. Stop.")
        return 0

    if cmd == "sweep":
        tasks, errors = board.load()
        prs = open_prs()
        for p in prs:
            p["_task"] = task_of(p)
            for label in ("in-progress", "synthesizer"):
                if label in labels(p) and is_stale(p, label):
                    relabel(p["number"], label, ORPHAN)
                    comment(p["number"], f"Orphaned by the lock sweep: {describe(p, label)}. It holds nothing now; "
                                         "the next run adopts it and resumes from its branch (ADR-0028).")
                    print(f"orphaned #{p['number']}")
                    p["labels"] = [l for l in p["labels"] if l["name"] != label] + [{"name": ORPHAN}]
        orphans = [p for p in prs if ORPHAN in labels(p)]
        synth = sorted([p for p in prs if role_label_of(p) == "synthesizer"], key=lambda p: p["number"])
        for p in orphans:
            reason = None
            if role_label_of(p) == "synthesizer":
                if synth and p["number"] < synth[-1]["number"]:
                    reason = f"a newer synthesizer run (#{synth[-1]['number']}) exists"
            elif not errors and p["_task"] in tasks and tasks[p["_task"]]["status"] in ("done", "dropped", "review"):
                reason = f"{p['_task']} is `{tasks[p['_task']]['status']}` on main"
            if reason:
                comment(p["number"], f"Closed by the lock sweep: {reason}. The branch stays for reference.")
                api_write("PATCH", f"pulls/{p['number']}", [("state", "closed")])
                print(f"closed orphan #{p['number']}: {reason}")
        print("sweep done")
        return 0

    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
