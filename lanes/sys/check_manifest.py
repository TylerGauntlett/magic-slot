#!/usr/bin/env python3
"""release/MANIFEST.md cannot go stale unseen (T-0511). Run by `release checks` on every pull request.

    python3 lanes/sys/check_manifest.py              # exit 1 on a problem
    python3 lanes/sys/check_manifest.py --self-test  # plant one fault of each kind and require it to be caught

The page is the index of the deliverable and copies nothing. This fails when:

1. a figure stands on it: a digit, a `$`, or a number word from "two" up, outside IDs (`T-0511`, `OP-9`), link targets
   and names in backticks. The one exception is FIGURES, each compared with its source;
2. a link is dead: the file or the heading it names is gone;
3. a workflow under "Held by" does not exist, is not started by pull requests, or does not start on any file of the row's
   own Path or "Generated from"; or a row names none;
4. a path in backticks under Path or "Generated from" that starts with a folder of this repository is gone, or a tracked
   file under release/ is in no row's Path;
5. a guide's status here (the bold word that opens the cell) is not the word on that guide's own `Status:` line.

It cannot tell whether a sentence without a figure is still true ("Priced, not ordered."): that is the reviewer's.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_trigger_paths as triggers  # noqa: E402  (GitHub's `paths` syntax, the workflows, the tracked files)

ROOT = Path(__file__).resolve().parents[2]
PAGE = "release/MANIFEST.md"
HEAD = ["Asset", "Path", "Source lane", "Generated from", "Check", "Held by", "Status"]
# figure as written -> (file, pattern whose group is the number): the only figures the page may give
FIGURES = {"{} days": ("lanes/bom/build_bom.py", r"(?m)^STALE_DAYS = (\d+)")}
WORDS = re.compile(r"\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|(?:thir|four|fif|six|seven|eigh|nine)teen|"
                   r"(?:twen|thir|for|fif|six|seven|eigh|nine)ty|hundred|thousand|dozen)\b", re.I)


def slug(heading: str) -> str:
    """GitHub's anchor of a heading."""
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def figures(text: str, read) -> list[str]:
    out = []
    for form, (file, pattern) in FIGURES.items():
        m = re.search(pattern, read(file))
        if not m:
            out.append(f"{file} no longer gives the number of \"{form}\": move its pattern in FIGURES")
        else:
            text = re.sub(rf"(?<![\w.,$]){re.escape(form.format(m.group(1)))}\b", "", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)                             # link targets
    text = re.sub(r"`(?=[^`\s]*[A-Za-z])[^`\s]+`", "", text)              # names, not `39 rows`
    text = re.sub(r"\b[A-Z]{1,4}-\d+\b", "", text)                       # IDs
    text = re.sub(r"(?m)^\d+\. ", "", text)                              # a numbered list
    for n, line in enumerate(text.splitlines(), 1):
        for m in re.finditer(r"\$?\d[\d.,]*|\$", line):
            out.append(f"line {n}: the figure \"{m.group(0)}\" (… {line[max(0, m.start() - 30):m.end() + 20].strip()} …): link the page that gives it instead")
        out += [f"line {n}: the count \"{m.group(0)}\": link the page that gives it instead" for m in WORDS.finditer(line)]
    return out


def table(text: str) -> tuple[list[dict], list[str]]:
    lines = [[c.strip() for c in l.strip().strip("|").split("|")] for l in text.splitlines() if l.startswith("|")]
    if not lines or lines[0] != HEAD:
        return [], [f"the table's columns are not {', '.join(HEAD)}"]
    bad = [f"row \"{l[0]}\" has {len(l)} cells, not {len(HEAD)}" for l in lines if len(l) != len(HEAD)]
    return [dict(zip(HEAD, l)) for l in lines[2:] if len(l) == len(HEAD)], bad


def repo_paths(cell: str, files: set[str]) -> tuple[set[str], list[str]]:
    """(tracked files the cell's backticked paths name, paths that name none)."""
    tops, hit, gone = {f.split("/")[0] for f in files if "/" in f}, set(), []
    for name in re.findall(r"`([^`]+)`", cell):
        name = name.split()[0]                                           # `cad/print_set.py --write`
        if "/" not in name or name.split("/")[0] not in tops:
            continue
        got = {f for f in files if f == name or f.startswith(name.rstrip("/") + "/")}
        hit |= got
        if not got:
            gone.append(name)
    return hit, gone


def check(text: str, workflows: dict, files: set[str], read) -> list[str]:
    out = figures(text, read)
    for target in re.findall(r"\]\(([^)]+)\)", text):
        if "://" in target:
            continue
        file, _, anchor = target.partition("#")
        path = triggers.norm("release/" + file)
        if path not in files:
            out.append(f"dead link {target}: no such file")
        elif anchor and anchor not in {slug(h) for h in re.findall(r"(?m)^#+ (.*)$", read(path))}:
            out.append(f"dead link {target}: {path} has no such heading")
    rows, bad = table(text)
    out += bad
    named = {wf.get("name"): wf for wf in workflows.values()}
    held = {PAGE}
    for row in rows:
        own, gone = repo_paths(row["Path"], files)
        source, gone2 = repo_paths(row["Generated from"], files)
        held |= own
        out += [f"{row['Asset']}: {p} is gone" for p in gone + gone2]
        # a name in brackets is a job of the workflow before it
        holders = re.findall(r"`([^`]+)`", re.sub(r"\([^)]*\)", "", row["Held by"]))
        if not holders:
            out.append(f"{row['Asset']}: no workflow under \"Held by\"")
        for name in holders:
            paths = triggers.filters(named[name])[0] if name in named else False
            if name not in named:
                out.append(f"{row['Asset']}: no workflow is named `{name}`")
            elif paths is False:
                out.append(f"{row['Asset']}: pull requests do not start `{name}`")
            elif paths is not None and not any(triggers.matches(f, paths) for f in own | source):
                out.append(f"{row['Asset']}: `{name}` does not start on this row's files or sources")
        for f in sorted(own):
            said = re.search(r"(?m)^Status:\W*(\w[\w ]*\w)", read(f)) if f.startswith("release/guide/") else None
            here = re.match(r"\*\*([^*.]+)", row["Status"])
            if said and (not here or not re.match(re.escape(here.group(1)) + r"\b", said.group(1))):
                out.append(f"{row['Asset']}: its status here is \"{here.group(1) if here else 'none'}\", {f} says \"{said.group(1)}\"")
            elif f.startswith("release/guide/") and not said:
                out.append(f"{row['Asset']}: {f} has no `Status:` line")
    out += [f"{f} is in no row" for f in sorted(files) if f.startswith("release/") and f not in held]
    return out


def read_file(path: str) -> str:
    return (ROOT / path).read_text()


def self_test() -> int:
    page, wfs, files = read_file(PAGE), triggers.load(), triggers.FILES
    real = check(page, wfs, files, read_file)
    assert not real, real

    def caught(want, text=page, workflows=wfs, tracked=files, read=read_file):
        assert (text, workflows, tracked, read) != (page, wfs, files, read_file), f"nothing was planted for: {want}"
        got = check(text, workflows, tracked, read)
        assert any(want in p for p in got), (want, got)

    def put(old, new):
        assert old in page, f"the self-test plants its fault at \"{old}\", which is gone"
        return page.replace(old, new, 1)
    # 1. stale figures: the two the task found, a price, one spelled out, one in backticks, a date, and the 30 days moved
    for planted in ("39 rows", "39 plates", "$1,467.33", "fourteen", "`39 rows`", "`1784.72`", "2026-12-06", "31 days"):
        kind = "the count" if planted == "fourteen" else "the figure"
        caught(kind, put("**Draft.** Sliced", f"**Draft.** {planted}, sliced"))
        caught(kind, page + f"\nToday: {planted}.\n")
    caught('the figure "30"', read=lambda p: read_file(p).replace("STALE_DAYS = 30", "STALE_DAYS = 45"))
    caught("move its pattern", read=lambda p: read_file(p).replace("STALE_DAYS = 30", "OLD = 30"))
    # 2. links
    caught("no such file", put("order-03-one-order.md#", "order-04.md#"))
    caught("no such heading", read=lambda p: read_file(p).replace("## What waits", "## Not yet"))
    # 3. workflows
    caught("no workflow is named `cad`", workflows={k: v for k, v in wfs.items() if v["name"] != "cad"})
    caught("do not start `order point`", put("| `bom`, `release checks`, `demo` |", "| `order point` |"))
    caught("`sim camera` does not start", put("| `bom`, `release checks`, `demo` |", "| `sim camera` |"))
    caught("no workflow under", put("| `bom`, `release checks`, `demo` |", "| by hand |"))
    # 4. files
    caught("release/print/new.md is in no row", tracked=files | {"release/print/new.md"})
    caught("cad/sliced.json is gone", tracked=files - {"cad/sliced.json"})
    row = next(l for l in page.splitlines() if l.startswith("| Setup guide"))
    caught("release/guide/SETUP.md is in no row", page.replace(row + "\n", ""))
    # 5. a guide that moved on
    caught('SETUP.md says "Built once"', read=lambda p: read_file(p).replace("Status: Draft", "Status: Built once") if "SETUP" in p else read_file(p))
    caught("columns are not", put("| Held by |", "| Workflow |"))
    print("self-test ok")
    return 0


def main() -> int:
    problems = check(read_file(PAGE), triggers.load(), triggers.FILES, read_file)
    for p in problems:
        print(f"::error file={PAGE}::{p}")
    print(f"{PAGE}: " + (f"{len(problems)} problem(s)" if problems else "ok"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(self_test() if "--self-test" in sys.argv else main())
