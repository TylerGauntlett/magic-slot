#!/usr/bin/env python3
"""First release checks (T-0114; lanes/qa/RECORD.md decision 3).

Reports what stands between `release/` and an honest release, and fails only where a pull request makes it worse.

  1. Assumed values: every evidence tag under `release/` that rests on an assumption (`[assumed]`, and the
     `[derived from assumed]` family), by file and line.
  2. Unknown part IDs: every S-, P- or F- ID used under `release/` or `human/bench/` that has no register row.
     S- and F- rows live in `release/bom/bom.csv`; P- rows in the print plan `release/print/print-plan.md` once it
     exists, until then in the allocation table of ADR-0012 section 7 (the only place P- IDs are handed out).
  3. Task records: a task at `review` or `done` must have its finding (`lanes/<lane>/findings/<id>.md`) and its run
     log (`sync/runs/<claimed_by>.md`, or `<claimed_by>-<id>.md`), and no two tasks may share a run id. Tasks that
     broke these rules before the check existed are listed in EXCEPTIONS with the reason.
  4. ADR-0023's order-point lines OP-8 to OP-11: met or not, with the reason (T-0138 builds all fourteen on this).

Checks 1 and 2 fail only when a count rises above BASELINE: lowering a count is progress, so lower the baseline in
the same pull request. Check 3 fails on any new violation. Check 4 never fails: the release is honestly unfinished.

Run: python3 lanes/qa/release_checks.py          (exit 1 when a check fails)
     python3 lanes/qa/release_checks.py --test   (self-test on scratch copies)
"""
import csv
import re
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "meta"))
import board  # noqa: E402

# Counts on main when this check was written [measured: this script, 2026-12-09, commit 2cfeb41].
# A pull request that lowers a count lowers the number here; one that raises it fails.
# 16 = the 13 counted by T-0114, one in the register (S-054, T-0102) and two in STYLE.md (T-0116), all three in
# review beside T-0114 and merged in the same synthesizer run (R-20261209-0523-synth).
BASELINE = {"assumed": 16, "unknown_ids": 1}

# Tasks that broke the record rules before they were checked, and why (T-0114). Never add a new one to pass CI:
# fix the task file or write the missing log.
EXCEPTIONS = {
    # claimed_by emptied when R-20261206-1016-synth set them done; the run log is named after the worker.
    "T-0094": "claimed_by emptied by R-20261206-1016-synth; run log R-20261206-0924-worker",
    "T-0097": "claimed_by emptied by R-20261206-1016-synth; run log R-20261206-1003-worker",
    "T-0144": "claimed_by emptied by R-20261206-1016-synth; run log R-20261206-0920-worker",
    "T-0159": "claimed_by emptied by R-20261206-1016-synth; run log R-20261206-0951-worker",
}
# Run ids shared by two tasks before T-0107 made a worker's run id end in its task id.
SHARED_RUN_IDS = {
    "R-20261201-2023-worker": {"T-0012", "T-0014"},
    "R-20261201-2040-worker": {"T-0019", "T-0040"},
    "R-20261201-2101-worker": {"T-0051", "T-0053"},
    "R-20261205-0126-worker": {"T-0081", "T-0091"},
}

ASSUMED = re.compile(r"\[[^\]\n]*\bassumed\b[^\]\n]*\]")
PART_ID = re.compile(r"\b([SPF])-(\d{3})[a-z]?\b")
P_ROW = re.compile(r"^\|\s*(P-\d{3})\s*\|", re.M)


def text_files(*dirs):
    for d in dirs:
        for p in sorted((ROOT / d).rglob("*")):
            if p.is_file() and p.suffix in (".md", ".csv", ".txt", ".cfg", ".config", ".env", ".sh", ".py", ".json"):
                yield p


def assumed_values():
    out = []
    for p in text_files("release"):
        for n, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
            out += [(p.relative_to(ROOT).as_posix(), n, m.group(0)) for m in ASSUMED.finditer(line)]
    return out


def register():
    bom = ROOT / "release" / "bom" / "bom.csv"
    ids = {row["id"] for row in csv.DictReader(bom.open())} if bom.exists() else set()
    plan = ROOT / "release" / "print" / "print-plan.md"
    if plan.exists():
        ids |= set(P_ROW.findall(plan.read_text()))
        source = "release/print/print-plan.md"
    else:
        adr = ROOT / "docs" / "decisions" / "ADR-0012-f1-reconciliation.md"
        ids |= set(P_ROW.findall(adr.read_text()))
        source = "ADR-0012 section 7 (no print plan yet)"
    return ids, source


def unknown_ids():
    known, source = register()
    where = defaultdict(list)
    for p in text_files("release", "human/bench"):
        for n, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
            for m in PART_ID.finditer(line):
                pid = f"{m.group(1)}-{m.group(2)}"
                if pid not in known:
                    where[pid].append(f"{p.relative_to(ROOT).as_posix()}:{n}")
    return dict(sorted(where.items())), source


def task_records(tasks=None):
    tasks = tasks if tasks is not None else board.load()[0]
    problems, ids = [], defaultdict(set)
    for tid, t in sorted(tasks.items()):
        if t.get("status") not in ("review", "done") or tid in EXCEPTIONS:
            continue
        if not (ROOT / "lanes" / t["lane"] / "findings" / f"{tid}.md").exists():
            problems.append(f"{tid}: {t['status']} with no finding lanes/{t['lane']}/findings/{tid}.md")
        run = (t.get("claimed_by") or "").strip()
        if not run:
            problems.append(f"{tid}: {t['status']} with no claimed_by, so no run log can be found")
            continue
        ids[run].add(tid)
        runs = ROOT / "sync" / "runs"
        if not ((runs / f"{run}.md").exists() or (runs / f"{run}-{tid}.md").exists()):
            problems.append(f"{tid}: no run log sync/runs/{run}.md")
    for run, owners in sorted(ids.items()):
        if len(owners) > 1 and SHARED_RUN_IDS.get(run) != owners:
            problems.append(f"run id {run} is used by {', '.join(sorted(owners))}")
    return problems


def order_point(guides_skeleton):
    """OP-8 to OP-11 of ADR-0023, as far as files can show them. Returns [(line, met, reason)]."""
    rows = list(csv.DictReader((ROOT / "release" / "bom" / "bom.csv").open()))
    cutoff = date.today() - timedelta(days=30)
    old = [r["id"] for r in rows if not r.get("date_verified") or date.fromisoformat(r["date_verified"]) < cutoff]
    nosub = [r["id"] for r in rows if not (r.get("substitute") or "").strip()]
    machine = [r["id"] for r in rows if "machine" in (r.get("used_in") or "").lower()]
    op8 = []
    if old:
        op8.append(f"{len(old)} of {len(rows)} rows verified over 30 days ago ({', '.join(old[:5])}{' …' if len(old) > 5 else ''})")
    if nosub:
        op8.append(f"{len(nosub)} rows with no substitute")
    op8.append(f"{len(machine)} of {len(rows)} rows name the machine in used_in; the manifest-to-row check and the "
               "generated order are not built (T-0102, T-0120)")
    plan = ROOT / "release" / "print" / "print-plan.md"
    op9 = "release/print/print-plan.md exists; names-every-P-ID-once is not checked yet" if plan.exists() \
        else "no release/print/ and no print plan"
    fw = ROOT / "release" / "firmware"
    have_install = any((ROOT / "release").rglob("install*.sh"))
    op10 = (f"firmware folder {'present' if fw.exists() else 'missing'}; install script "
            f"{'present' if have_install else 'missing (T-0158)'}; the pin-table and clean-image checks of "
            "release/MANIFEST.md are not run here")
    guides = ["ASSEMBLY.md", "SETUP.md", "USER_MANUAL.md"]
    missing = [g for g in guides if not (ROOT / "release" / "guide" / g).exists()]
    op11 = f"guides missing: {', '.join(missing)}; " if missing else ""
    op11 += (f"skeleton: {', '.join(guides_skeleton)}; " if guides_skeleton else "") + "no cold read yet"
    return [("OP-8", False, "; ".join(op8)), ("OP-9", False, op9), ("OP-10", False, op10), ("OP-11", False, op11)]


def skeleton_guides():
    out = []
    for g in ("ASSEMBLY.md", "SETUP.md", "USER_MANUAL.md"):
        p = ROOT / "release" / "guide" / g
        if p.exists() and re.search(r"(?im)^status:\s*skeleton|\bskeleton\b", p.read_text()[:600]):
            out.append(g)
    return out


def main():
    failed = False

    assumed = assumed_values()
    print(f"## 1. Assumed values under release/: {len(assumed)} (baseline {BASELINE['assumed']})")
    for f, n in sorted(Counter(f for f, _, _ in assumed).items()):
        print(f"  {f}: {n}")
    for f, line, tag in assumed:
        print(f"    {f}:{line} {tag}")
    if len(assumed) > BASELINE["assumed"]:
        print(f"FAIL: {len(assumed)} assumed values, more than the baseline {BASELINE['assumed']}")
        failed = True

    unknown, source = unknown_ids()
    print(f"\n## 2. Part IDs under release/ and human/bench/ with no register row: {len(unknown)} "
          f"(baseline {BASELINE['unknown_ids']}; P- IDs read from {source})")
    for pid, places in unknown.items():
        print(f"  {pid}: {', '.join(places)}")
    if len(unknown) > BASELINE["unknown_ids"]:
        print(f"FAIL: {len(unknown)} unknown IDs, more than the baseline {BASELINE['unknown_ids']}")
        failed = True

    problems = task_records()
    print(f"\n## 3. Task records (finding, run log, unique run id): {len(problems)} problem(s); "
          f"{len(EXCEPTIONS)} tasks and {len(SHARED_RUN_IDS)} shared run ids excepted")
    for p in problems:
        print(f"  FAIL: {p}")
    failed |= bool(problems)

    print("\n## 4. Order point, ADR-0023 OP-8 to OP-11 (reported, never fails)")
    for line, met, why in order_point(skeleton_guides()):
        print(f"  {line}: {'met' if met else 'NOT met'} — {why}")

    print("\nresult: " + ("FAIL" if failed else "ok"))
    return 1 if failed else 0


def self_test():
    """The checks must catch what they claim to: a new assumed tag, a new unknown ID, a task with no finding."""
    global ROOT
    import shutil
    import tempfile
    real = ROOT
    tmp = Path(tempfile.mkdtemp())
    for d in ("release", "human/bench", "docs/decisions", "tasks", "lanes", "sync/runs", "meta", "human"):
        if (real / d).exists() and not (tmp / d).exists():
            shutil.copytree(real / d, tmp / d)
    ROOT = tmp
    try:
        base_a, base_u = len(assumed_values()), len(unknown_ids()[0])
        g = tmp / "release" / "guide" / "ASSEMBLY.md"
        g.write_text(g.read_text() + "\nA new figure, 3 mm [assumed], with S-999 and P-998.\n")
        assert len(assumed_values()) == base_a + 1, "a new [assumed] was not counted"
        assert set(unknown_ids()[0]) >= {"S-999", "P-998"}, "a new unknown ID was not found"
        assert len(unknown_ids()[0]) == base_u + 2
        tasks = {"T-9999": {"status": "done", "lane": "qa", "claimed_by": "R-20991231-2359-worker-T-9999"},
                 "T-9998": {"status": "review", "lane": "qa", "claimed_by": "R-20991231-2359-worker-T-9999"},
                 "T-9997": {"status": "todo", "lane": "qa", "claimed_by": ""}}
        probs = task_records(tasks)
        assert any("T-9999" in p and "no finding" in p for p in probs), probs
        assert any("no run log" in p for p in probs), probs
        assert any("is used by T-9998, T-9999" in p for p in probs), probs
        assert not any("T-9997" in p for p in probs), probs
        (tmp / "lanes" / "qa" / "findings" / "T-9999.md").write_text("x")
        (tmp / "lanes" / "qa" / "findings" / "T-9998.md").write_text("x")
        (tmp / "sync" / "runs" / "R-20991231-2359-worker-T-9999.md").write_text("x")
        probs = task_records({"T-9999": tasks["T-9999"]})
        assert probs == [], probs
    finally:
        ROOT = real
        shutil.rmtree(tmp)
    print("self-test ok")
    return 0


if __name__ == "__main__":
    sys.exit(self_test() if "--test" in sys.argv else main())
