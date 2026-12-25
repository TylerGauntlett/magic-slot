#!/usr/bin/env python3
"""Clerical bookkeeping for reviewer and synthesizer runs (ADR-0029). Stdlib only.

Everything here is mechanical, so no model should spend tokens doing it by hand. Every command is
idempotent: running it twice for the same task changes nothing the second time.

  bookkeep.py merged T-nnnn        all of the below for one merged finding: status done, route, calls
  bookkeep.py status T-nnnn S      set a task's status in its front matter (done, rework, ...)
  bookkeep.py route T-nnnn         append the finding's "Impacts on other lanes" to each lane's INBOX.md
  bookkeep.py calls T-nnnn         number the finding's judgment calls, append them to human/calls/CALLS.md
                                   and to the "new" block of human/REVIEW.md section 5
  bookkeep.py call "<call>" "<chose>" "<alternative>" "<cost>" [--by synthesizer]
                                   record one call a reviewer or synthesizer made itself
  bookkeep.py fold T-nnnn "<what they are about>" ["<cost>"]
                                   shorten a finding's rows in the "new" block to one pointer row, when
                                   human/REVIEW.md nears its limit (CALLS.md keeps them all; `reviewer` and
                                   `synthesizer` work in place of the task id)
  bookkeep.py trim                 keep each lane INBOX.md to its newest entries (route does this as it goes)
  bookkeep.py roll                 synthesizer, once a run: the "new" calls become "the run before" (one line)
  bookkeep.py since                the previous synthesizer's merge commit on main (deepens a shallow clone to find it)
  bookkeep.py human-input [--diff] commits to human/ since then that are not agent merges (Tyler's edits, human-assist)
  bookkeep.py pending              review notes in sync/reviews/ waiting for the synthesizer
  bookkeep.py sizes                the files every session reads, against their limits
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CALLS = ROOT / "human" / "calls" / "CALLS.md"
REVIEW = ROOT / "human" / "REVIEW.md"
REVIEWS = ROOT / "sync" / "reviews"
NEW, PREV, END = "<!-- calls:new -->", "<!-- calls:previous -->", "<!-- calls:end -->"
INBOX_KEEP = 60  # newest entries kept in a lane's INBOX.md (they grow at the bottom); older move to INBOX-archive.md
# Files a cold session reads every time, and their ceilings (checked by `board.py validate`).
LIMITS = {"sync/DIGEST.md": ("lines", 150), "human/REVIEW.md": ("bytes", 50_000),
          "meta/PROTOCOL.md": ("bytes", 32_000), "CLAUDE.md": ("bytes", 8_000)}
NOTE_LIMIT = 4_000  # bytes per review note in sync/reviews/


def finding(tid):
    hits = sorted(ROOT.glob(f"lanes/*/findings/{tid}.md"))
    if not hits:
        sys.exit(f"bookkeep: no finding lanes/*/findings/{tid}.md")
    return hits[0]


def section(text, title):
    m = re.search(rf"^## {re.escape(title)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def task_file(tid):
    hits = sorted((ROOT / "tasks").glob(f"{tid}*.md"))
    if not hits:
        sys.exit(f"bookkeep: no task file tasks/{tid}*.md")
    return hits[0]


def status(tid, new):
    p = task_file(tid)
    t = p.read_text()
    t2 = re.sub(r"^status: *\S*", f"status: {new}", t, count=1, flags=re.M)
    if t2 != t:
        p.write_text(t2)
    print(f"{tid}: status {new}")


def impacts(tid):
    """[(lane, text)] from the finding's 'Impacts on other lanes' bullets: - `lane` (…): text."""
    out, cur = [], None
    for line in section(finding(tid).read_text(), "Impacts on other lanes").splitlines():
        m = re.match(r"^- `([a-z]+)`[^:]*:\s*(.*)", line)
        if m:
            cur = [m.group(1), m.group(2).strip()]
            out.append(cur)
        elif cur and line.startswith("  ") and line.strip():
            cur[1] += " " + line.strip()
        else:
            cur = None
    return [(lane, text) for lane, text in out if text and not text.lower().startswith("none")]


def short(text, limit=240):
    first = re.split(r"(?<=[.;])\s", text, maxsplit=1)[0]
    return first if len(first) <= limit else first[: limit - 1].rstrip() + "…"


def trim(inbox, lane, lines):
    """Keep the newest INBOX_KEEP entries (inboxes grow at the bottom); move older ones to INBOX-archive.md."""
    entries = [i for i, l in enumerate(lines) if l.startswith("- ")]
    if len(entries) <= INBOX_KEEP:
        return lines
    first, cut = entries[0], entries[-INBOX_KEEP]
    old, lines = lines[first:cut], lines[:first] + lines[cut:]
    arch = inbox.with_name("INBOX-archive.md")
    prior = (arch.read_text().rstrip("\n") if arch.exists()
             else f"# Inbox archive — `{lane}`\n\nOlder entries, oldest first. Agents do not read this file.\n")
    arch.write_text(prior + "\n" + "\n".join(l for l in old if l.strip()) + "\n")
    return lines


def trim_all():
    for inbox in sorted(ROOT.glob("lanes/*/INBOX.md")):
        lines = inbox.read_text().splitlines()
        new = trim(inbox, inbox.parent.name, lines)
        if new != lines:
            inbox.write_text("\n".join(new).rstrip("\n") + "\n")
            print(f"{inbox.parent.name}: kept {INBOX_KEEP} newest entries")


def route(tid):
    path = finding(tid).relative_to(ROOT).as_posix()
    for lane, text in impacts(tid):
        inbox = ROOT / "lanes" / lane / "INBOX.md"
        if not inbox.exists():
            print(f"{tid}: no lane {lane}; skipped")
            continue
        lines = inbox.read_text().splitlines()
        if any(l.startswith(f"- from {tid}:") for l in lines):
            continue
        lines.append(f"- from {tid}: {short(text)} → see `{path}`")
        lines = trim(inbox, lane, lines)
        inbox.write_text("\n".join(lines).rstrip("\n") + "\n")
        print(f"{tid} → {lane}")


def next_call():
    nums = [int(n) for f in (CALLS, REVIEW) for n in re.findall(r"\bC-(\d+)\b", f.read_text())]
    return max(nums, default=0) + 1


def cells(row):
    return [c.strip() for c in row.strip().strip("|").split("|")]


def judgment_calls(tid):
    rows = []
    for line in section(finding(tid).read_text(), "Judgment calls").splitlines():
        if not line.startswith("|") or re.match(r"^\|\s*-+", line):
            continue
        c = cells(line)
        if c[0].lower() in ("call", "#", ""):
            continue
        rows.append((c + ["", "", "", ""])[:4])
    return rows


def add_calls(rows, by):
    """rows: [[call, chose, alternative, cost]]. Appends new ones; returns the numbers given."""
    known = CALLS.read_text()
    given, out = [], []
    n = next_call()
    for call, chose, alt, cost in rows:
        label = f"{call} ({by})"
        if f"| {label} |" in known:
            continue
        out.append(f"| **C-{n}** | {label} | {chose} | {alt} | {cost} |")
        given.append(n)
        n += 1
    if not out:
        return given
    CALLS.write_text(known.rstrip("\n") + "\n" + "\n".join(out) + "\n")
    t = REVIEW.read_text()
    if NEW in t and PREV in t:
        a, b = t.index(NEW), t.index(PREV)
        block = t[a:b].rstrip("\n")
        t = t[:a] + block + "\n" + "\n".join(out) + "\n\n" + t[b:]
        REVIEW.write_text(t)
    else:
        print("bookkeep: human/REVIEW.md has no calls markers; added to CALLS.md only")
    return given


def calls(tid):
    given = add_calls(judgment_calls(tid), tid)
    print(f"{tid}: calls " + (f"C-{given[0]} to C-{given[-1]}" if given else "none new"))


NEW_BLOCK = (NEW + "\n### New since the last synthesizer run\n\n"
             "| # | Call | Chose | Alternative | Cost to switch later |\n| --- | --- | --- | --- | --- |\n")


def row_calls(row):
    """Every call number a row of section 5 stands for, from its first cell only (other cells may cite old calls).
    Reads `**C-1**`, `**C-1, C-3**` and both ways a range was written: `**C-1 to C-3**`, `**C-1** to **C-3**`."""
    if not row.startswith("|"):
        return []
    nums = []
    for a, b in re.findall(r"C-(\d+)(?:\s+to\s+C-(\d+))?", cells(row)[0].replace("*", "")):
        nums += range(int(a), int(b or a) + 1)
    return nums


def span(nums):
    """[1, 2, 3, 5] -> 'C-1 to C-3, C-5'."""
    runs = []
    for n in sorted(set(nums)):
        if runs and n == runs[-1][1] + 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    return ", ".join(f"C-{a}" if a == b else f"C-{a} to C-{b}" for a, b in runs)


def fold(by, about, cost="A few lines"):
    if "|" in about + cost or "\n" in about + cost:
        sys.exit("bookkeep: a '|' or a line break in the text would break the table")
    t = REVIEW.read_text()
    a, b = t.index(NEW), t.index(PREV)
    lines = t[a:b].split("\n")
    mine = [i for i, l in enumerate(lines) if row_calls(l) and len(cells(l)) > 1 and cells(l)[1].endswith(f"({by})")]
    if not mine:
        sys.exit(f"bookkeep: no row of {by} among the new calls in human/REVIEW.md")
    nums = [n for i in mine for n in row_calls(lines[i])]
    recorded = {n for l in CALLS.read_text().splitlines() for n in row_calls(l)}
    lost = [n for n in nums if n not in recorded]
    if lost:
        sys.exit(f"bookkeep: {span(lost)} not in human/calls/CALLS.md; nothing folded")
    lines[mine[0]] = f"| **{span(nums)}** | {about} ({by}) | See [`CALLS.md`](calls/CALLS.md) | – | {cost} |"
    for i in reversed(mine[1:]):
        del lines[i]
    REVIEW.write_text(t[:a] + "\n".join(lines) + t[b:])
    print(f"{by}: {span(nums)} in one row; human/REVIEW.md is {REVIEW.stat().st_size} bytes")


def roll():
    t = REVIEW.read_text()
    a, b, c = t.index(NEW), t.index(PREV), t.index(END)
    nums = sorted(n for line in t[a:b].splitlines() for n in row_calls(line))
    prev = (f"The run before: C-{nums[0]} to C-{nums[-1]}, in [`human/calls/CALLS.md`](calls/CALLS.md).\n\n"
            if nums else t[b + len(PREV):c].strip("\n") + "\n\n")
    REVIEW.write_text(t[:a] + NEW_BLOCK + "\n" + PREV + "\n" + prev + t[c:])
    print("rolled: " + (f"C-{nums[0]} to C-{nums[-1]} now 'the run before'" if nums else "no new calls"))


def git(*args):
    """What git prints. A git that fails stops the run: an empty answer would read as "nothing found"."""
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"bookkeep: git {' '.join(args[:2])} failed: {r.stderr.strip() or r.returncode}")
    return r.stdout.strip()


def _merged_synthesizer():
    """The newest merged synthesizer run HEAD holds: its squash commit's subject ends `(#N)`. A run's own claim
    commit also starts `Synthesizer run`, without that ending."""
    for line in git("log", "--format=%h %s", "HEAD").splitlines():
        h, _, subj = line.partition(" ")
        if re.match(r"Synthesizer run .*\(#\d+\)$", subj):
            return h
    return ""


def _cut_short(base):
    """True when this clone lacks commits that `base..HEAD` should hold. A shallow clone stops at the commits listed
    in .git/shallow; when all of those are `base` or older, nothing newer is missing."""
    if git("rev-parse", "--is-shallow-repository") != "true":
        return False
    if not base:
        return True
    edge = set(Path(ROOT, git("rev-parse", "--git-path", "shallow")).read_text().split())
    return bool(edge & set(git("rev-list", f"{base}..HEAD").split()))


def since():
    """The previous synthesizer's merge commit, "" when the whole history holds none. Sessions start from a shallow
    clone, so fetch more history until the answer is certain, and stop with a message if that fails."""
    depth = 100
    while _cut_short(base := _merged_synthesizer()):
        if depth > 1_000_000:
            sys.exit("bookkeep: this clone stays shallow however much is fetched; run it in a full clone")
        git("fetch", "--quiet", f"--deepen={depth}", "origin")
        depth *= 4
    return base


def human_input(show_diff):
    base = since()
    rng = f"{base}..HEAD" if base else "HEAD"
    found = []
    for line in git("log", "--format=%h %s", rng, "--", "human/").splitlines():
        h, _, subj = line.partition(" ")
        if re.match(r"(T-\d{4}\b|Reviewer run |Synthesizer run ).*\(#\d+\)$", subj):
            continue  # an agent's merged pull request; one titled otherwise is Tyler's or a human-assist session's
        found.append(line)
        print(line)
        if show_diff:
            print(git("show", "--format=", "--unified=1", h, "--", "human/"))
    if not found:
        print(f"no human input since {base or 'the start'}")


def pending():
    notes = sorted(REVIEWS.glob("T-*.md")) if REVIEWS.exists() else []
    for n in notes:
        print(n.relative_to(ROOT).as_posix())
    print(f"{len(notes)} review note(s) pending")
    return notes


def size_errors():
    errs = []
    for rel, (kind, limit) in LIMITS.items():
        p = ROOT / rel
        if not p.exists():
            continue
        n = len(p.read_text().splitlines()) if kind == "lines" else p.stat().st_size
        if n > limit:
            errs.append(f"{rel}: {n} {kind}, limit {limit} (ADR-0029: every session reads it; move detail out)")
    for p in sorted(REVIEWS.glob("*.md")) if REVIEWS.exists() else []:
        if p.stat().st_size > NOTE_LIMIT:
            errs.append(f"{p.relative_to(ROOT).as_posix()}: {p.stat().st_size} bytes, limit {NOTE_LIMIT}")
    return errs


def main():
    a = sys.argv[1:]
    cmd = a[0] if a else ""
    if cmd == "merged" and len(a) == 2:
        status(a[1], "done")
        route(a[1])
        calls(a[1])
    elif cmd == "status" and len(a) == 3:
        status(a[1], a[2])
    elif cmd == "route" and len(a) == 2:
        route(a[1])
    elif cmd == "calls" and len(a) == 2:
        calls(a[1])
    elif cmd == "call" and len(a) in (5, 7):
        by = a[a.index("--by") + 1] if "--by" in a else "reviewer"
        given = add_calls([a[1:5]], by)
        print(f"C-{given[0]}" if given else "already recorded")
    elif cmd == "fold" and len(a) in (3, 4):
        fold(*a[1:])
    elif cmd == "trim":
        trim_all()
    elif cmd == "roll":
        roll()
    elif cmd == "since":
        print(since() or "none")
    elif cmd == "human-input":
        human_input("--diff" in a)
    elif cmd == "pending":
        pending()
    elif cmd == "sizes":
        errs = size_errors()
        print("\n".join(errs) or "ok: every always-read file is within its limit")
        return 1 if errs else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
