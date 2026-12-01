#!/usr/bin/env python3
"""Run lock for magic-slot. One open pull request per lock label at a time.

  lock.py check worker|synthesizer   exit 0 if free, 1 if held (prints the holder)
  lock.py busy                       task ids named in any open pull request, comma-separated
  lock.py mine <pr-number> <label>   exit 0 if that PR is open, labelled, and the oldest holder

Uses the GitHub REST API through `gh api` (GraphQL is not available in agent sessions).
"""
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone

REPO = "TylerGauntlett/magic-slot"
LABELS = {"worker": "in-progress", "synthesizer": "synthesizer"}
STALE_HOURS = {"in-progress": 6, "synthesizer": 3}


def api(path):
    out = subprocess.run(["gh", "api", f"repos/{REPO}/{path}"], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"lock: cannot reach GitHub ({out.stderr.strip()}); treat the lock as HELD and stop")
    return json.loads(out.stdout)


def open_prs():
    return [i for i in api("issues?state=open&per_page=100") if "pull_request" in i]


def holders(label):
    prs = [p for p in open_prs() if label in [l["name"] for l in p["labels"]]]
    return sorted(prs, key=lambda p: p["number"])


def hours_since_last_commit(number):
    commits = api(f"pulls/{number}/commits?per_page=100")
    stamp = commits[-1]["commit"]["committer"]["date"] if commits else api(f"pulls/{number}")["created_at"]
    then = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return (datetime.now(timezone.utc) - then).total_seconds() / 3600


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "check":
        label = LABELS[sys.argv[2]]
        held = holders(label)
        if not held:
            print(f"free: no open '{label}' pull request")
            return 0
        h = held[0]
        idle = hours_since_last_commit(h["number"])
        stale = " STALE" if idle > STALE_HOURS[label] else ""
        print(f"held by #{h['number']} \"{h['title']}\" (last commit {idle:.1f} h ago){stale}")
        return 1
    if cmd == "busy":
        ids = sorted({m for p in open_prs() for m in re.findall(r"T-\d{4}", p["title"])})
        print(",".join(ids))
        return 0
    if cmd == "mine":
        number, label = int(sys.argv[2]), LABELS.get(sys.argv[3], sys.argv[3])
        # GitHub's issue list can lag a few seconds behind a new label, so retry before giving up.
        for attempt in range(4):
            held = holders(label)
            if any(p["number"] == number for p in held):
                break
            time.sleep(5)
        if held and held[0]["number"] == number:
            print(f"#{number} holds the '{label}' lock")
            return 0
        print(f"#{number} does not hold the '{label}' lock" + (f"; #{held[0]['number']} does" if held else "; it is closed or unlabelled"))
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
