#!/usr/bin/env python3
"""Check the guides in release/guide/ against release/guide/STYLE.md (T-0021).

    python3 lanes/docs/check_guides.py            # draft rules
    python3 lanes/docs/check_guides.py --release  # also: no [assumed], OPEN or unallocated part

Rules checked:
  * a guide whose status line says Skeleton holds headings and comments only, and every
    heading below the title is followed by a `<!-- source: ... -->` comment;
  * every `### Step n.n · Title` has the fields STYLE.md requires, exactly one Do, in order;
  * every S- ID a step cites is in release/bom/bom.csv;
  * STYLE.md contains at least one well-formed step (the worked example).
Exit status 1 on any error. Standard library only.
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "release" / "guide"
ORDER = ["Parts", "Tools", "Screen", "Picture", "Warning", "Do", "Check", "If not"]
REQUIRED = {
    "ASSEMBLY.md": ["Parts", "Tools", "Picture", "Do", "Check", "If not"],
    "SETUP.md": ["Tools", "Picture", "Do", "Check", "If not"],
    "USER_MANUAL.md": ["Screen", "Picture", "Do", "Check", "If not"],
    "STYLE.md": ["Parts", "Tools", "Picture", "Do", "Check", "If not"],
}
STEP = re.compile(r"^### Step (\d+\.\d+[a-z]?) · (.+)$")
FIELD = re.compile(r"^- \*\*(.+?):\*\* ?(.*)$")


def bom_ids():
    with open(ROOT / "release" / "bom" / "bom.csv", newline="") as f:
        return {row["id"] for row in csv.DictReader(f)}


def check_skeleton(name, lines, errors):
    status_seen = False
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if not s or s.startswith("#") or (s.startswith("<!--") and s.endswith("-->")):
            continue
        if s.startswith("Status: Skeleton") and not status_seen:
            status_seen = True
            continue
        errors.append(f"{name}:{i}: a skeleton holds headings and comments only: {s[:60]!r}")
    for i, line in enumerate(lines):
        if line.startswith("##"):
            nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
            if not nxt.startswith("<!-- source:"):
                errors.append(f"{name}:{i + 1}: heading without a source comment: {line.strip()!r}")


def steps(lines):
    """Yield (line number, number, title, [(field, text)]) for each step."""
    cur = None
    for i, line in enumerate(lines, 1):
        m = STEP.match(line)
        if m:
            if cur:
                yield cur
            cur = (i, m.group(1), m.group(2), [])
        elif cur:
            if line.startswith("#"):
                yield cur
                cur = None
            else:
                f = FIELD.match(line)
                if f:
                    cur[3].append((f.group(1), f.group(2)))
    if cur:
        yield cur


def check_steps(name, lines, ids, release, errors, warnings):
    n = 0
    for lineno, num, title, fields in steps(lines):
        n += 1
        where = f"{name}:{lineno}: step {num}"
        names = [f for f, _ in fields]
        if not title[0].isupper():
            errors.append(f"{where}: title must start with a verb, capitalised")
        for req in REQUIRED[name]:
            if req not in names:
                errors.append(f"{where}: missing field {req}")
        for f in names:
            if f not in ORDER:
                errors.append(f"{where}: unknown field {f}")
            elif names.count(f) > 1:
                errors.append(f"{where}: field {f} appears more than once (one action per step)")
        known = [f for f in names if f in ORDER]
        if known != sorted(known, key=ORDER.index):
            errors.append(f"{where}: fields out of order; expected {', '.join(ORDER)}")
        for f, text in fields:
            if not text.strip():
                errors.append(f"{where}: field {f} is empty")
            if f == "Parts":
                for sid in re.findall(r"\bS-\d{3}\b", text):
                    if sid not in ids:
                        errors.append(f"{where}: {sid} is not in release/bom/bom.csv")
                if "P- not allocated" in text:
                    (errors if release else warnings).append(f"{where}: printed part without a P- ID")
            if release and ("[assumed" in text or text.startswith("OPEN")):
                errors.append(f"{where}: {f} carries [assumed] or OPEN")
    return n


def main():
    release = "--release" in sys.argv
    errors, warnings, ids = [], [], bom_ids()
    for name in REQUIRED:
        path = GUIDE / name
        if not path.exists():
            errors.append(f"{name}: missing")
            continue
        lines = path.read_text().splitlines()
        skeleton = any(l.startswith("Status: Skeleton") for l in lines[:6])
        if skeleton:
            check_skeleton(name, lines, errors)
            if release:
                errors.append(f"{name}: still a skeleton")
        n = check_steps(name, lines, ids, release, errors, warnings)
        if name == "STYLE.md" and n == 0:
            errors.append("STYLE.md: no worked example step found")
        print(f"{name}: {'skeleton, ' if skeleton else ''}{n} step(s)")
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("ERROR:", e)
    print("ok" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
