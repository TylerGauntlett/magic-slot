#!/usr/bin/env python3
"""Run lock for magic-slot (ADR-0009, ADR-0010).

Workers: one open `in-progress` pull request per lane, at most `max_workers` in total, and never a
task already named in an open pull request. Synthesizer: one open `synthesizer` pull request.
A pull request's task is the first T-nnnn in its title; its lane comes from that task's file.

  lock.py pick [--lane X] [--model M]  the task this run should take (exit 1 if none); prefers lane X if
                                 free; with --model, only tasks of that tier (opus or fable, ADR-0024).
                                 Refuses at the worker cap or the review cap. Its second line is the run
                                 id to use: R-YYYYMMDD-HHMM-worker-T-nnnn, unique because a task is in
                                 at most one open pull request
  lock.py mine <pr> worker       exit 0 if that PR still holds its lane's lock (run before every push)
  lock.py capacity               what could start now, and what a finishing run should fire next
  lock.py check synthesizer      exit 0 if free, 1 if held; a STALE lock counts as free, and names the
                                 pull request the new run must close before it opens its own
  lock.py mine <pr> synthesizer  exit 0 if that PR holds the synthesizer lock
  lock.py check worker           summary of worker locks (exit 1 if at the cap)
  lock.py busy                   task ids named in any open pull request, comma-separated
  lock.py stale <pr> <role>      exit 0 if that PR's lock is STALE, 1 if it is live (the run-lock
                                 workflow uses this, so the rule lives in one place)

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
    workers = [p for p in prs if "in-progress" in labels(p)]
    for p in workers:
        p["_task"] = task_of(p)
        p["_lane"] = tasks.get(p["_task"], {}).get("lane")
    busy_tasks = {t for p in prs for t in re.findall(r"T-\d{4}", p["title"])}
    return tasks, prs, workers, busy_tasks


def candidates(tasks, workers, busy_tasks, model=None):
    """Ready tasks that may start now: not already in a PR, lane not held. One per lane, best first.
    With model, only tasks of that worker tier (ADR-0024)."""
    held = {p["_lane"] for p in workers}
    out, seen = [], set()
    for t in board.ready(tasks):
        if model and board.model_of(t) != model:
            continue
        if t["id"] in busy_tasks or t["lane"] in held or t["lane"] in seen:
            continue
        seen.add(t["lane"])
        out.append(t)
    return out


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
        cands = candidates(tasks, workers, busy_tasks, model)
        if not cands:
            print("nothing to pick: no ready task in a free lane" + (f" for model {model}" if model else ""))
            return 1
        want = args[args.index("--lane") + 1] if "--lane" in args else None
        t = next((c for c in cands if c["lane"] == want), cands[0])
        print(f"{t['id']} {t['lane']} {t['_path']} model={board.model_of(t)}")
        print(f"run id: {run_id(t['id'])}")
        return 0

    if cmd == "capacity":
        tasks, prs, workers, busy_tasks = state()
        cands = candidates(tasks, workers, busy_tasks)[: max(0, cap - len(workers))]
        review = [p for p in prs if "review" in labels(p)]
        synth = [p for p in prs if "synthesizer" in labels(p)]
        print(f"workers running: {len(workers)} of {cap}" + "".join(f"\n  {describe(p, 'in-progress')}" for p in workers))
        live = [p for p in synth if not is_stale(p, "synthesizer")]
        synth_state = "held" if live else ("STALE" if synth else "free")
        print(f"awaiting review: {len(review)} (cap {LIMITS['review_cap']}); synthesizer lock: {synth_state}"
              + "".join(f"\n  {describe(p, 'synthesizer')}" for p in synth))
        if not LIMITS["chain"]:
            print("NEXT: nothing (chaining is off in meta/limits.json)")
        elif len(review) >= LIMITS["review_cap"] or (review and not cands and not workers):
            print("NEXT: nothing (synthesizer already running)" if live else "NEXT: fire synthesizer")
        elif cands:
            print("NEXT: fire worker for lanes: " + ", ".join(f"{c['lane']} ({board.model_of(c)})" for c in cands))
        else:
            print("NEXT: nothing")
        return 0

    if cmd == "check" and args[1:] == ["worker"]:
        _, _, workers, _ = state()
        for p in workers:
            print("held: " + describe(p, "in-progress"))
        print(f"{len(workers)} of {cap} workers running")
        return 1 if len(workers) >= cap else 0

    if cmd == "check" and args[1:] == ["synthesizer"]:
        held = [p for p in open_prs() if "synthesizer" in labels(p)]
        if not held:
            print("free: no open 'synthesizer' pull request")
            return 0
        live = [p for p in held if not is_stale(p, "synthesizer")]
        if live:
            print("held by " + describe(live[0], "synthesizer"))
            return 1
        for p in held:
            print("free: stale lock " + describe(p, "synthesizer"))
        print("close first, with a comment, then take the lock: " + " ".join(f"#{p['number']}" for p in held))
        return 0

    if cmd == "mine" and len(args) == 3:
        number, role = int(args[1]), args[2]
        label = "in-progress" if role == "worker" else "synthesizer"
        # GitHub's issue list can lag a few seconds behind a new label, so retry before giving up.
        for _ in range(4):
            tasks, prs, workers, _ = state()
            pool = workers if role == "worker" else [p for p in prs if label in labels(p)]
            me = next((p for p in pool if p["number"] == number), None)
            if me:
                break
            time.sleep(5)
        if not me:
            print(f"#{number} does not hold a lock: it is closed or not labelled '{label}'")
            return 1
        older = [p for p in pool if p["number"] < number]
        if role == "synthesizer":
            # A stale older lock no longer holds (the new run should already have closed it).
            rival = next((p for p in older if not is_stale(p, "synthesizer")), None)
        else:
            rival = next((p for p in older if p["_lane"] == me["_lane"] or p["_task"] == me["_task"]), None)
            if not rival and len(older) >= cap:
                print(f"#{number} is over the cap of {cap} workers")
                return 1
            dup = next((p for p in prs if p["number"] < number and me["_task"] and me["_task"] in p["title"]), None)
            rival = rival or dup
        if rival:
            print(f"#{number} does not hold the lock; #{rival['number']} is older and has the same lane or task")
            return 1
        print(f"#{number} holds the lock" + (f" for lane {me['_lane']}" if role == "worker" else ""))
        return 0

    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
