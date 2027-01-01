#!/usr/bin/env python3
"""Task board for magic-slot. Stdlib only.

  board.py validate   check every task file, that the files every session reads stay within their size
                      limits (meta/bookkeep.py LIMITS, ADR-0029), and that no tracked file still holds a merge
                      conflict's marker lines (T-0584); exit 1 on problems
  board.py next [--skip T-0001,T-0002]   list ready tasks, best first
  board.py render     rewrite BOARD.md
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATUSES = {"todo", "claimed", "review", "done", "blocked", "rework", "dropped"}
PHASES = ["F0", "F1", "F2", "F3", "F4", "F5"]
NEEDS = re.compile(r"^(bench:B-\d{3}|order:O-\d{3})(,\s*(bench:B-\d{3}|order:O-\d{3}))*$")
MODELS = ("opus", "fable")  # worker tier per task (ADR-0024); absent means opus
REQUIRED = ["id", "title", "lane", "phase", "status", "priority", "depends_on", "needs", "outputs"]


def parse(path):
    text = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise ValueError("missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        key, _, val = line.partition(":")
        val = val.strip()
        if val.startswith("[") and val.endswith("]"):
            val = [v.strip() for v in val[1:-1].split(",") if v.strip()]
        meta[key.strip()] = val
    meta["_path"] = path.relative_to(ROOT).as_posix()
    return meta


def lanes():
    return {p.name for p in (ROOT / "lanes").iterdir() if (p / "LANE.md").exists()}


def gates():
    text = (ROOT / "human" / "GATES.md").read_text()
    return {g for g in re.findall(r"^- \[[xX]\] \*\*(G\d)\*\*", text, re.M)}


def records():
    text = (ROOT / "human" / "GATES.md").read_text()
    return dict((lane, mark.lower() == "x") for mark, lane in re.findall(r"^- \[([ xX])\] \*\*L-(\w+)\*\*", text, re.M))


def load():
    tasks, errors = {}, []
    for path in sorted((ROOT / "tasks").glob("T-*.md")):
        try:
            t = parse(path)
        except ValueError as e:
            errors.append(f"{path.name}: {e}")
            continue
        for key in REQUIRED:
            if key not in t:
                errors.append(f"{path.name}: missing '{key}'")
        if t.get("id") in tasks:
            errors.append(f"{path.name}: duplicate id {t['id']}")
        tasks[t.get("id", path.stem)] = t
    return tasks, errors


def validate(tasks, errors):
    known = lanes()
    recs = records()
    for lane in sorted(known):
        if not (ROOT / "lanes" / lane / "RECORD.md").exists():
            errors.append(f"lanes/{lane}: missing RECORD.md")
        if lane not in recs:
            errors.append(f"human/GATES.md: no L-{lane} line")
    for tid, t in tasks.items():
        name = t["_path"]
        if not name.split("/")[-1].startswith(tid):
            errors.append(f"{name}: filename does not start with id {tid}")
        if t.get("status") not in STATUSES:
            errors.append(f"{name}: bad status '{t.get('status')}'")
        if t.get("phase") not in PHASES:
            errors.append(f"{name}: bad phase '{t.get('phase')}'")
        if t.get("lane") not in known:
            errors.append(f"{name}: unknown lane '{t.get('lane')}'")
        if t.get("priority") not in {"0", "1", "2", "3"}:
            errors.append(f"{name}: priority must be 0, 1, 2 or 3 (0 = top of the queue, ADR-0022)")
        for dep in t.get("depends_on") or []:
            if dep not in tasks:
                errors.append(f"{name}: depends on unknown task {dep}")
        needs = t.get("needs") or "none"
        if t.get("status") == "blocked" and needs == "none":
            errors.append(f"{name}: blocked but 'needs' is none")
        if needs != "none" and not NEEDS.match(needs):
            errors.append(f"{name}: needs '{needs}' is not allowed; use none, bench:B-nnn or order:O-nnn "
                          "(questions never block: decide, record a judgment call, keep going — ADR-0014)")
        if (t.get("model") or "opus") not in MODELS:
            errors.append(f"{name}: model must be opus or fable (ADR-0024)")
        if t.get("status") in ("claimed", "review") and not t.get("claimed_by"):
            errors.append(f"{name}: {t['status']} but no claimed_by")
    import bookkeep  # same folder; the size limits live there with the scripts that keep the files small
    errors.extend(bookkeep.size_errors())
    # dependency cycles
    state = {}

    def visit(tid, trail):
        if state.get(tid) == 2 or tid not in tasks:
            return
        if state.get(tid) == 1:
            errors.append("dependency cycle: " + " -> ".join(trail + [tid]))
            return
        state[tid] = 1
        for dep in tasks[tid].get("depends_on") or []:
            visit(dep, trail + [tid])
        state[tid] = 2

    for tid in tasks:
        visit(tid, [])
    return errors


def marker_errors(root=ROOT):
    """A line for every merge conflict marker left in a tracked text file (T-0584).

    Only the opening and closing markers count: a line of `=======` alone is a heading underline in Markdown.
    `git grep` reads the files as they stand in the checkout and skips binary ones; outside a repository (a scratch
    copy) it reads every file. A search that cannot run is an error, never a pass.
    """
    cmd = ["git", "-C", str(root), "-c", "grep.fallbackToNoIndex=true",
           "grep", "--no-color", "-I", "-n", "-z", "-E", "^(<<<<<<<|>>>>>>>) "]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError as e:
        return [f"conflict markers: git could not be started ({e})"]
    if r.returncode > 1:  # 1 is "nothing found"
        return [f"conflict markers: the search failed: {r.stderr.strip()}"]
    found = {}  # a file still unmerged is listed once per side
    for path, line, mark in re.findall(r"^([^\0\n]+)\0(\d+)\0(.{7})", r.stdout, re.M):
        found[path, line] = f"{path}:{line}: left-over merge conflict marker '{mark}' (to quote one, indent the line)"
    if r.returncode == 0 and not found:
        return ["conflict markers: git found some, but its output could not be read"]
    return list(found.values())


def why_not_ready(t, tasks, open_gates):
    if t["status"] not in ("todo", "rework"):
        return t["status"]
    idx = PHASES.index(t["phase"])
    if idx > 0 and f"G{idx - 1}" not in open_gates:
        return f"gate G{idx - 1}"
    waiting = [d for d in t["depends_on"] if tasks[d]["status"] != "done"]
    if waiting:
        return "waits on " + ", ".join(waiting)
    if t["needs"] not in ("none", ""):
        return "needs " + t["needs"]
    return None


def model_of(t):
    """The worker tier a task asks for (ADR-0024). Absent means opus."""
    return t.get("model") or "opus"


def ready(tasks):
    open_gates = gates()
    out = [t for t in tasks.values() if why_not_ready(t, tasks, open_gates) is None]
    # rework first, then priority, then id
    return sorted(out, key=lambda t: (t["status"] != "rework", t["priority"], t["id"]))


def render(tasks):
    open_gates = gates()
    lines = ["# Board", "", "Generated by `python3 meta/board.py render`. Do not edit by hand.", ""]
    lines.append("Gates ticked: " + (", ".join(sorted(open_gates)) or "none"))
    recs = records()
    lines += ["", "## Lane reports", "", "| Lane | Report status | Reviewed by Tyler |", "| --- | --- | --- |"]
    for lane in sorted(recs):
        m = re.search(r"^Status: (.+)$", (ROOT / "lanes" / lane / "RECORD.md").read_text(), re.M)
        lines.append(f"| {lane} | {m.group(1) if m else '?'} | {'yes' if recs[lane] else 'no'} |")
    lines += ["", "## Ready", ""]
    rd = ready(tasks)
    lines += [f"- `{t['id']}` [{t['lane']}] P{t['priority']} — {t['title']}" for t in rd] or ["- nothing ready"]
    for phase in PHASES:
        rows = [t for t in tasks.values() if t["phase"] == phase]
        if not rows:
            continue
        lines += ["", f"## {phase}", "", "| Task | Lane | Status | Waiting on | Title |", "| --- | --- | --- | --- | --- |"]
        for t in sorted(rows, key=lambda t: t["id"]):
            reason = why_not_ready(t, tasks, open_gates)
            status = "ready" if reason is None else t["status"]
            wait = "" if reason in (None, t["status"]) else reason
            lines.append(f"| [{t['id']}]({t['_path']}) | {t['lane']} | {status} | {wait} | {t['title']} |")
    (ROOT / "BOARD.md").write_text("\n".join(lines) + "\n")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "next"
    tasks, errors = load()
    errors = validate(tasks, errors) if not errors else errors
    if cmd == "validate":  # not for `render`, which is how a conflict in BOARD.md is resolved
        errors = marker_errors() + errors
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    if cmd == "validate":
        print(f"ok: {len(tasks)} tasks")
    elif cmd == "next":
        skip = set(sys.argv[sys.argv.index("--skip") + 1].split(",")) if "--skip" in sys.argv else set()
        rd = [t for t in ready(tasks) if t["id"] not in skip]
        for t in rd:
            print(f"{t['id']}  [{t['lane']}] P{t['priority']}  {t['title']}  ({t['_path']})")
        if not rd:
            print("nothing ready")
    elif cmd == "render":
        render(tasks)
        print("BOARD.md written")
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
