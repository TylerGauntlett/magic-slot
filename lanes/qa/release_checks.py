#!/usr/bin/env python3
"""First release checks (T-0114; lanes/qa/RECORD.md decision 3).

Reports what stands between `release/` and an honest release, and fails only where a pull request makes it worse.

  1. Assumed values: every evidence tag under `release/` that rests on an assumption (`[assumed]`, and the
     `[derived from assumed]` family), by place (file, line, step or part) and by what settles it. Rule below (T-0394).
  2. Unknown part IDs: every S-, P- or F- ID used under `release/` or `human/bench/` that has no register row.
     S- and F- rows live in `release/bom/bom.csv`; P- rows in the print plan `release/print/print-plan.md` once it
     exists, until then in the allocation table of ADR-0012 section 7 (the only place P- IDs are handed out).
  3. Task records: a task at `review` or `done` must have its finding (`lanes/<lane>/findings/<id>.md`) and its run
     log (`sync/runs/<claimed_by>.md`, or `<claimed_by>-<id>.md`), and no two tasks may share a run id. Tasks that
     broke these rules before the check existed are listed in EXCEPTIONS with the reason.
  4. ADR-0023's order-point lines OP-8 to OP-11: met, not met with the reason, or by hand (`meta/order_point.py`
     prints all fourteen on this, T-0138).
  5. Ties between a threshold and the firmware (T-0161): `[probe] samples_tolerance` in
     `simulation/klipper/config/machine.cfg` equals TH-H1 in `lanes/qa/thresholds.md`.
  6. Pocket ids in the live documents (T-0227): the ICDs, the interfaces README, the bench pages, `thresholds.md` and
     the Markdown under `release/` name pockets by column (ICD-01 section 2). A pocket id past the largest wall a
     starter serves, a station, bay or tray named by an id that is not the firmware's (`machine.cfg`), or a scratch
     pocket that is not in ICD-01's data file (`ICD-01-wall.json`) fails. ADRs,
     findings and run logs are history and are not read (ADR-0021). Check 6 has no baseline: nothing on `main` fails it.
  7. Bench marks copied from a script (T-0321): TH-H6 (homing over-travel), TH-V2 (the cover loop), B-002 step 45
     (the cart plate), TH-P16 (a held card's hang, T-0471) and TH-T4 (the rig's cycle, T-0622) against `home_overtravel.py`, `cover_sensor.py`,
     `section_check.py`, `held_card_hang.py` and `cycle_time.py`; and B-007's TH-P16, TH-F5, TH-F13 and TH-V1 (b) (the first build, T-0481)
     against `held_card_hang.py`, `bin_placement.py` and `magnet_pull.py`. It runs them all. It says
     that page and script disagree, not which is right: the pull request that moves the script brings the page after
     it, whatever its lane. A mark whose wording is no longer found fails too: move its pattern in `expected_marks()`.
     The calibration's figures (T-0531) are read as text, nothing is run: ICD-03 section 6 (b)'s words and tables, and
     `JOINT_STOPS` in `simulation/twin/test_calibration.py`, against TH-H5, TH-J2c, TH-J2d, TH-C1 and TH-F12 in
     `thresholds.md`, B-002, B-006 and B-007, and ICD-03's own words on the joints; and how long a calibration takes at
     two, three and four columns in ICD-04, `STATE_MACHINE.md`, `SETUP.md` and `USER_MANUAL.md` (T-0576). A figure the source no longer has
     fails every page that quotes it. What stays unheld: the list above `MARK_TEXTS`.

Check 1's rule (T-0394): **tag an assumed figure where it is used, and say in the tag what settles it.** Any number of
such tags pass; nothing is gained by moving a figure under another chapter's tag. The form, anywhere in the tag:
    `[assumed: the clip stops 1 mm inside; settled by B-006]`    a bench page in `human/bench/`
    `[derived from assumed: ICD-02 section 8; settled by the first build]`
    `[assumed; settled by T-0419]`    a task, when a page read or a drawing settles it and no bench does
A tag that does not say so ("bare": `[assumed]`), or names a page or task that does not exist, fails, unless it is one of
the tags in OLD_TAGS, which stood before the rule: they are known by file and exact words, so a new bare tag cannot take
the place of one that went, and an old tag that is reworded must say what settles it. OLD_TAGS and BASELINE only shrink; a
row whose tag is gone is printed, not failed, so another lane need not edit this file. What the check cannot see: a figure
with no tag at all, and whether the page named really measures it. Both are the reviewer's. No tag of either kind may be
left at the release (`check_guides.py --release`; `meta/PHASES.md`, F5).

Check 2 fails on any unknown ID that is not in BASELINE's set, so one unknown ID cannot be swapped for
another (T-0138); remove an ID from the set when its row lands. Check 3 fails on any new violation. Check 4 never
fails: the release is honestly unfinished. Checks 5 and 7 fail whenever a tie does not hold. Check 7 needs numpy
(`cover_sensor.py`, `section_check.py`) and fails without it; `--test` then leaves those two scripts out and says so.

Matching (T-0138, T-0215): evidence tags in any case (`[Assumed]` counts); part IDs of three to five digits
(`S-12345`); the text files read are those in TEXT_SUFFIXES, which include YAML, TOML, HTML, XML, G-code, SVG,
JavaScript and files with no suffix. Not read: binary print files (`.3mf`, `.stl`, `.step`) and images.

Run: python3 lanes/qa/release_checks.py          (exit 1 when a check fails)
     python3 lanes/qa/release_checks.py --test   (self-test on scratch copies)
"""
import ast
import contextlib
import csv
import importlib.util
import io
import json
import math
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "meta"))
import board  # noqa: E402

# Counts on main when this check was written [measured: this script, 2026-12-09, commit 2cfeb41].
# "assumed" is the number of tags in OLD_TAGS; the workflow fails a pull request that raises it.
# 16 = the 13 counted by T-0114, one in the register (S-054, T-0102) and two in STYLE.md (T-0116), all three in
# review beside T-0114 and merged in the same synthesizer run (R-20261209-0523-synth).
# T-0138: unknown IDs are a set, not a count. T-0204 retired the last one (S-019, B-002 no longer names it).
BASELINE = {"assumed": 16, "unknown_ids": set()}

# The tags that stood before T-0394's rule and do not say what settles them: {file: {tag: how many}}. Never add one.
OLD_TAGS = {
    "release/MANIFEST.md": {
        "[assumed]": 2,
    },
    "release/bom/bom.csv": {
        "[assumed from the SKU]": 1,
    },
    "release/guide/ASSEMBLY.md": {
        "[assumed]": 1,
        "[derived from assumed: ICD-02 sections 4 and 6 to 8 and lanes/elec/scripts/cable_runs.py, whose routing factor is a guess; ADR-0019 decision 3; places from CAD; the tray switches: findings T-0415, T-0228]": 1,
        "[assumed remedy; no joint has been printed]": 1,
        "[derived from assumed: ADR-0016 Amendment 3 C7 items 7 and 9; ICD-01 section 6, hard stop row and X home row; finding T-0380]": 1,
        "[derived from assumed: ADR-0016 Amendment 3 C8, \"The coupler, the shaft and the lift screw's end\"]": 1,
        "[derived from assumed: ADR-0016 Amendment 3 C1 to C9; the parts' drawings]": 1,
        "[assumed: about 1 mm; no clip has been printed]": 1,
        "[derived from assumed: ADR-0018 Amendment 2, finding T-0188]": 1,
    },
    "release/guide/STYLE.md": {
        "[assumed remedy; no joint has been printed]": 1,
        "[assumed]": 4,
    },
}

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

TAG = re.compile(r"\[[^\]\n]*\]")
TAG_MD = re.compile(r"\[(?:[^\]\n]|\n(?!\s*\n))*\]")    # over a line break, never over an empty line
PART_ID = re.compile(r"\b([SPF])-(\d{3,5})[a-z]?\b")
# T-0215 added .xml, .gcode, .svg, .js and files with no suffix (`Makefile`, `printer`); a binary file among them is
# read with errors replaced, so it can only add IDs that are not there, never hide one.
TEXT_SUFFIXES = (".md", ".csv", ".txt", ".cfg", ".config", ".env", ".sh", ".py", ".json",
                 ".yaml", ".yml", ".toml", ".html", ".ini", ".service", ".conf", ".xml", ".gcode", ".svg", ".js", "")
P_ROW = re.compile(r"^\|\s*(P-\d{3,4})\s*\|", re.M)


def text_files(*dirs):
    for d in dirs:
        for p in sorted((ROOT / d).rglob("*")):
            if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES:
                yield p


def assumed_values():
    """Every assumption tag under `release/`: [(file, line, tag)]. In Markdown a tag may run over a line break."""
    out = []
    for p in text_files("release"):
        text = p.read_text(errors="replace")
        for m in (TAG_MD if p.suffix.lower() == ".md" else TAG).finditer(text):
            if re.search(r"\bassumed\b", m.group(0), re.I):
                out.append((p.relative_to(ROOT).as_posix(), text.count("\n", 0, m.start()) + 1, " ".join(m.group(0).split())))
    return out


def step_of(file, line):
    """Where a tag stands, in a reader's words: the guide's step or section, the register's row, or nothing."""
    lines = (ROOT / file).read_text(errors="replace").splitlines()[:line]
    if file.endswith(".csv"):
        return lines[-1].split(",", 1)[0]
    if file.endswith(".md"):
        return next((h.lstrip("# ").split(" · ")[0] for h in reversed(lines) if re.match(r"#{1,4} ", h)), "")
    return ""


def settled_by(tag):
    """What a tag says will settle it: (names, problem). Names are bench pages, tasks and "the first build"."""
    said = re.search(r"\bsettled by\b(.*)", tag, re.I)
    if not said:
        return [], "does not say what settles it"
    names = re.findall(r"\bB-\d{3}\b|\bT-\d{4}\b|\bthe first build\b", said.group(1))
    if not names:
        return [], 'names no bench page, task or "the first build" after "settled by"'
    for n in names:
        if n[:2] in ("B-", "T-") and not list((ROOT / ("human/bench" if n[0] == "B" else "tasks")).glob(f"{n}-*.md")):
            return names, f"names {n}, which does not exist"
    return names, None


def judge_assumed(tags):
    """Check 1's rule on [(file, line, tag)]: (settled {name: [tag]}, old tags still there, failures, old rows gone)."""
    left = {f: Counter(t) for f, t in OLD_TAGS.items()}
    settled, old, bad = defaultdict(list), [], []
    for item in tags:
        file, _, tag = item
        names, problem = settled_by(tag)
        if not problem:
            for n in dict.fromkeys(names):
                settled[n].append(item)
        elif left.get(file, {}).get(tag, 0) > 0:
            left[file][tag] -= 1
            old.append(item)
        else:
            bad.append((*item, problem))
    gone = [(f, t, n) for f, c in left.items() for t, n in c.items() if n]
    return dict(sorted(settled.items())), old, bad, gone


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


MET, NOT, HAND = "met", "not met", "by hand"
ORDER_PAGE = "human/orders/order-03-one-order.md"


def not_priced():
    """Rows of the one order's "Not priced yet" table (T-0120): decided lines with no read price."""
    page = ROOT / ORDER_PAGE
    if not page.exists():
        return None
    sect = page.read_text().split("## Not priced yet", 1)
    if len(sect) < 2:
        return None
    body = sect[1].split("\n## ", 1)[0]
    rows = [l for l in body.splitlines() if l.startswith("|") and not re.match(r"\|\s*(What|-+)\s*\|", l)]
    return [r.strip("|").split("|")[0].strip() for r in rows]


COMPONENTS = "demo/components.json"
# ADR-0023 Amendment 1, OP-8: the first words that exempt a register row from being drawn. The colon is part of the word,
# and no other reason exempts ("small part:", "thin film:" and "drawn by cad, not here" do not).
EXEMPT = ("fastener:", "consumable:", "wire:", "cable:", "small wiring part:")


def blueprint_rows(text=None):
    """(rows drawn, rows exempt, problem) from demo/components.json, by ADR-0023 Amendment 1 (T-0452).

    Drawn: a component or a run (`paths`) names the row. Exempt: its `excluded` reason begins with a word of EXEMPT; a
    row excluded twice needs both reasons to. Fails closed: a file that cannot be read, or is not in the known form,
    is a problem and accounts for no row at all."""
    none = frozenset(), frozenset()
    if text is None:
        try:
            text = (ROOT / COMPONENTS).read_text()
        except (OSError, ValueError):
            return *none, f"{COMPONENTS} cannot be read, so no row counts as drawn there or exempt"
    try:
        doc = json.loads(text)
    except ValueError:
        return *none, f"{COMPONENTS} is not JSON, so no row counts as drawn there or exempt"
    lists = [doc.get(k) for k in ("components", "paths", "excluded")] if isinstance(doc, dict) else [None]
    if not all(isinstance(v, list) and v and all(isinstance(e, dict) for e in v) for v in lists):
        return *none, (f"{COMPONENTS} has no filled components, paths and excluded lists (renamed?), so no row counts as "
                       "drawn there or exempt")
    components, paths, excluded = lists
    drawn = {e["bom_id"] for e in components + paths if isinstance(e.get("bom_id"), str)}
    exempt, refused = set(), set()
    for e in excluded:
        if isinstance(e.get("bom_id"), str):
            (exempt if str(e.get("reason")).startswith(EXEMPT) else refused).add(e["bom_id"])
    return frozenset(drawn), frozenset(exempt - refused), None


def manifest_rows(asm, rows, accounted=frozenset()):
    """ADR-0023 OP-8's two mappings: (bought parts whose model names no register row, machine rows left over).
    A machine row is left over when no bought part's model names it and it is not in `accounted`, the rows that
    `blueprint_rows` reads as drawn or exempt. The first list knows no exemption. None when the manifest cannot be read."""
    try:
        parts = asm["parts"]
        bought = {i["part"] for i in asm["instances"] if parts[i["part"]]["kind"] == "bought"}
    except (KeyError, TypeError):
        return None
    if not bought:
        return None
    named = {(parts[b].get("model") or {}).get("bom_id") for b in bought} - {None, ""}
    no_row = sorted(b for b in bought if (parts[b].get("model") or {}).get("bom_id") not in {r["id"] for r in rows})
    left = sorted(r["id"] for r in rows if r.get("use") == "machine" and r["id"] not in named | accounted)
    return no_row, left


def _read_date(s):
    try:
        return date.fromisoformat((s or "").strip())
    except ValueError:
        return None


HARDWARE = "software/service/hardware.py"


def missing_on_a_pi(text=None):
    """(parts, problem) from `MISSING_ON_A_PI` in software/service/hardware.py (T-0387): what the service still lacks to
    run the real machine. While it names anything, release/software/install.sh leaves the service switched off.

    Read from the source, never imported: the service's libraries are not on the order point's runner. Fails closed: a
    file, name or value that is not in the known form is a problem, never an empty list. An emptied list does not count
    while `build` still refuses the kind "pi" outright, because the program would then be switched on and end at once."""
    if text is None:
        try:
            text = (ROOT / HARDWARE).read_text()
        except OSError:
            return [], f"{HARDWARE} cannot be read, so whether the service can run the machine is not known"
    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        return [], f"{HARDWARE} does not parse (line {e.lineno})"
    stores = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == "MISSING_ON_A_PI"
              and not isinstance(n.ctx, ast.Load)]
    value = [n.value for n in tree.body
             if (isinstance(n, ast.Assign) and len(n.targets) == 1 and n.targets[0] in stores)
             or (isinstance(n, ast.AnnAssign) and n.target in stores)]
    if len(stores) != 1 or len(value) != 1:
        return [], f"{HARDWARE} does not set MISSING_ON_A_PI exactly once, at the top level (renamed or moved?)"
    try:
        parts = ast.literal_eval(value[0])
    except (ValueError, TypeError):
        parts = None
    if not isinstance(parts, (tuple, list)) or not all(isinstance(x, str) and x.strip() for x in parts):
        return [], f"MISSING_ON_A_PI in {HARDWARE} is not a plain list of texts"
    if parts:
        return list(parts), None
    build = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "build"]
    if len(build) != 1:
        return [], f"{HARDWARE} has no one `build`, so whether it refuses the real machine is not known"
    for n in ast.walk(build[0]):
        if isinstance(n, ast.If) and any(isinstance(c, ast.Constant) and c.value == "pi" for c in ast.walk(n.test)) \
                and any(isinstance(b, ast.Raise) for b in n.body):
            return [], f"MISSING_ON_A_PI is empty but `build` in {HARDWARE} (line {n.lineno}) still refuses the real machine"
    return [], None


def install_run(runs, wf):
    """Why an install workflow does not show its install on the Pi OS image at the commit: [] when it does."""
    r = runs.get(wf) or {}
    why = []
    if r.get("status", "completed") != "completed" or r.get("conclusion") != "success":
        why.append(f"{wf} {r.get('conclusion') or r.get('status') or 'did not run'} at the commit {r.get('url', '')}".rstrip())
    pi_os = {n: c for n, c in (r.get("jobs") or {}).items() if re.search(r"pi os", n, re.I)}
    bad = [f"{n} {c}" for n, c in pi_os.items() if c != "success"]
    if r and not pi_os:
        why.append(f"{wf} has no job on the Pi OS image")
    elif bad:
        why.append(f"{wf}'s job on the Pi OS image is not green ({', '.join(bad)})")
    return why


# Words of a step's Tools line that need no row in "Tools you must own": what every home has, and how one reaches the Pi.
# A new tool is in no list, so it fails by name; `polyimide` is the tape of row S-085.
HOUSEHOLD = {"none", "clock", "folded", "cloth", "felt", "pen", "laptop", "internet", "same", "login", "ssh", "scp", "stick", "keyboard", "screen"}
TOOL_ROWS = {"polyimide": "S-085"}


def unlisted_tools(texts=None):
    """Words of the three guides' Tools lines that the assembly guide's "Tools you must own" does not have: ["file:line word"] (T-0473)."""
    folder = ROOT / "release" / "guide"
    texts = texts or {g: (folder / g).read_text() for g in ("ASSEMBLY.md", "SETUP.md", "USER_MANUAL.md") if (folder / g).exists()}
    own = re.search(r"^### Tools you must own\n(.*?)(?=^##)", texts.get("ASSEMBLY.md", ""), re.M | re.S)
    if not own:
        return ["ASSEMBLY.md has no \"Tools you must own\""]
    words = set(re.findall(r"[a-z]{3,}", own.group(1).lower())) | HOUSEHOLD | {w for w, i in TOOL_ROWS.items() if i in register()[0]}
    out = []
    for g, text in texts.items():
        for n, line in enumerate(text.splitlines(), 1):
            m = re.search(r"\*\*Tools:\*\*(.*)", line)
            for w in re.findall(r"[a-z]{3,}", re.sub(r"\([^)]*\)", "", m.group(1)).lower()) if m else []:
                if not {w, w.rstrip("s"), w + "s"} & words:
                    out.append(f"{g}:{n} {w}")
    return out


def print_plan_problems(plan=None, workflow=None):
    """What OP-9 holds against release/print/print-plan.md and the job that builds the print set (T-0473): [] = nothing."""
    f = ROOT / "release" / "print" / "print-plan.md"
    if plan is None:
        if not f.exists():
            return ["no release/print/print-plan.md"]
        plan = f.read_text()
    workflow = workflow if workflow is not None else (ROOT / ".github" / "workflows" / "cad.yml").read_text()
    ids = P_ROW.findall(plan)
    every = set(P_ROW.findall((ROOT / "docs" / "decisions" / "ADR-0012-f1-reconciliation.md").read_text()))
    bom = ROOT / "release" / "bom" / "bom.csv"
    rows = {r["id"] for r in csv.DictReader(bom.open())} if bom.exists() else set()
    part = re.search(r"^## Every piece\n(.*?)(?=^## )", plan, re.M | re.S)
    lines = re.findall(r"^\| `(\w+)`(.*)$", part.group(1), re.M) if part else []
    none = [p for p, rest in lines if not any(c.strip() in rows for c in rest.split("|"))]
    why = []
    for text, bad in (("P- IDs named more than once", sorted({i for i in ids if ids.count(i) > 1})), ("P- IDs the plan does not name", sorted(every - set(ids))),
                      ("P- IDs with no row in ADR-0012 section 7", sorted(set(ids) - every)), ("pieces with no filament row", none),
                      ("tools a step names and the guide's list does not", unlisted_tools())):
        if bad:
            why.append(f"{text}: {', '.join(bad)}")
    if not lines:
        why.append("the plan lists no piece")
    live = [x.strip() for x in workflow.splitlines() if not x.strip().startswith("#")]
    if not any("cad/print_set.py --check" in x for x in live) or "name: print-set" not in live:
        why.append("cad.yml does not check the plan and build the print set (artifact `print-set`)")
    return why


def order_point(guides_skeleton, runs=None, today=None, asm=None, pending=..., bom_check=None):
    """OP-8 to OP-11 of ADR-0023, as far as files (and, given `runs`, the CI runs at one commit, and given `asm`,
    cad's manifest) can show them. Returns [(line, state, reason)], state one of MET, NOT, HAND.
    `pending` and `bom_check` (the --check exit code) replace what the files say; the self-test uses them."""
    import subprocess
    today = today or date.today()
    out = []

    # OP-8 (T-0120's amendment, T-0215): build_bom.py --check passes, "Not priced yet" is empty, no price older than
    # 30 days, every row has a substitute; and ADR-0023's two mappings, which need cad's manifest: every bought
    # instance maps to a row, and every machine row is drawn by cad, drawn by the blueprint or exempt (Amendment 1,
    # T-0452). Without the manifest the line is at best by hand.
    rows = list(csv.DictReader((ROOT / "release" / "bom" / "bom.csv").open()))
    cutoff = today - timedelta(days=30)
    old = [r["id"] for r in rows if not _read_date(r.get("date_verified")) or _read_date(r["date_verified"]) < cutoff]
    nosub = [r["id"] for r in rows if not (r.get("substitute") or "").strip()]
    if bom_check is None:
        bom_check = subprocess.run([sys.executable, str(ROOT / "lanes" / "bom" / "build_bom.py"), "--check"],
                                   capture_output=True, text=True, cwd=ROOT).returncode
    pending = not_priced() if pending is ... else pending
    why = []
    if not rows:
        why.append("release/bom/bom.csv has no rows")
    if bom_check:
        why.append("build_bom.py --check fails")
    if pending is None:
        why.append(f"no 'Not priced yet' table in {ORDER_PAGE}")
    elif pending:
        why.append(f"{len(pending)} decided lines not priced yet ({ORDER_PAGE})")
    if old:
        why.append(f"{len(old)} of {len(rows)} rows read over 30 days ago, before {cutoff}, or with no readable date "
                   f"({', '.join(old[:5])}{' …' if len(old) > 5 else ''})")
    if nosub:
        why.append(f"{len(nosub)} rows with no substitute ({', '.join(nosub[:5])}{' …' if len(nosub) > 5 else ''})")
    drawn, exempt, problem = blueprint_rows()
    if problem:
        why.append(problem)
    maps = manifest_rows(asm, rows, drawn | exempt) if asm is not None else None
    if asm is not None and maps is None:
        why.append("cad's manifest cannot be read for bought parts, so neither mapping is checked")
    elif maps:
        no_row, left = maps
        if no_row:
            why.append(f"{len(no_row)} bought parts in the manifest map to no row ({', '.join(no_row[:5])}"
                       f"{' …' if len(no_row) > 5 else ''})")
        if left:            # every one by name: this is the list of what is still to draw (T-0452)
            why.append(f"{len(left)} machine rows are neither drawn (cad's manifest, {COMPONENTS}) nor exempt "
                       f"({', '.join(left)})")
    oldest = min((r["date_verified"] for r in rows if _read_date(r.get("date_verified"))), default=None)
    if why:
        out.append(("OP-8", NOT, "; ".join(why)))
    elif asm is None:
        rest = sorted(r["id"] for r in rows if r.get("use") == "machine" and r["id"] not in drawn | exempt)
        out.append(("OP-8", HAND, f"{len(rows)} rows, register matches, nothing unpriced; NOT checked without cad's "
                                  "manifest (--assembly): every bought instance maps to a row, and cad draws the "
                                  f"{len(rest)} machine rows the blueprint neither draws nor exempts"
                                  f"{' (' + ', '.join(rest) + ')' if rest else ''}"))
    else:
        out.append(("OP-8", MET, f"{len(rows)} rows, register matches, nothing unpriced, every bought part has its row and "
                                 f"every machine row is drawn or exempt; oldest price {oldest}, stale after {_read_date(oldest) + timedelta(days=30)}"))

    # OP-9 (T-0473): the plan names every P- ID once and a filament row for each piece; `cad` builds the set and holds the plan
    # to the parts; every tool a guide step names is in the guide's own list.
    why = print_plan_problems()
    if runs is None:
        out.append(("OP-9", NOT if why else HAND, "; ".join(why) or "plan, filament rows and tools read; the print set is what `cad / build` "
                                                                     "builds: green at the commit?"))
    else:
        r = runs.get("demo.yml") or {}
        if (r.get("jobs") or {}).get("cad / build") != "success":
            why.append(f"`cad / build`, which builds the print set and checks the plan, is not green at the commit {r.get('url', '')}".rstrip())
        out.append(("OP-9", NOT, "; ".join(why)) if why else
                   ("OP-9", MET, "the plan names every P- ID once and a filament row for each piece, `cad / build` built the print set from "
                                 "it at the commit, and every tool a guide step names is in the guide's list"))

    # OP-10: firmware config loads and matches ICD-02 (fw-board); the firmware's and the service's installs pass on the
    # Pi OS image (fw-pi-install, service-install); the installed service can run the real machine (T-0387).
    why, hand = [], []
    if not (ROOT / "release" / "firmware" / "install.sh").exists():
        why.append("release/firmware/install.sh missing")
    if not (ROOT / "release" / "software" / "install.sh").exists():
        why.append("release/software/install.sh missing (the service's install)")
    lacking, problem = missing_on_a_pi()
    if problem:
        why.append(problem)
    if lacking:
        why.append(f"the service is installed switched off: {len(lacking)} part{'' if len(lacking) == 1 else 's'} missing "
                   f"to run the real machine ({HARDWARE}, MISSING_ON_A_PI): "
                   + ", ".join(f"({i}) {x}" for i, x in enumerate(lacking, 1)))
    if runs is None:
        hand.append("fw-board, fw-pi-install and service-install green at the commit, the two installs on the Pi OS image")
    else:
        r = runs.get("fw-board.yml") or {}
        if r.get("conclusion") != "success":
            why.append(f"fw-board.yml {r.get('conclusion') or 'did not run'} at the commit {r.get('url', '')}".rstrip())
        for wf in ("fw-pi-install.yml", "service-install.yml"):
            why += install_run(runs, wf)
    out.append(("OP-10", NOT, "; ".join(why + hand)) if why else
               ("OP-10", HAND if hand else MET, "; ".join(hand) or
                "the pin check and both installs on the Pi OS image green at the commit; the service lacks nothing to run the machine"))

    # OP-11: three guides, none a skeleton, every part ID registered; then the narrower cold read (qa RECORD decision 3).
    guides = ["ASSEMBLY.md", "SETUP.md", "USER_MANUAL.md"]
    missing = [g for g in guides if not (ROOT / "release" / "guide" / g).exists()]
    known, _ = register()
    bad = sorted({f"{m.group(1)}-{m.group(2)}" for g in guides if (ROOT / "release" / "guide" / g).exists()
                  for m in PART_ID.finditer((ROOT / "release" / "guide" / g).read_text())} - known)
    why = ([f"guides missing: {', '.join(missing)}"] if missing else []) + \
          ([f"skeleton: {', '.join(guides_skeleton)}"] if guides_skeleton else []) + \
          ([f"part IDs in the guides with no row: {', '.join(bad)}"] if bad else [])
    out.append(("OP-11", NOT, "; ".join(why + ["then the narrower cold read"])) if why else
               ("OP-11", HAND, "the narrower cold read, lanes/qa/RECORD.md decision 3, at the commit"))
    return out


def ties():
    """Check 5 (T-0161): values that must equal a threshold. Returns [(name, threshold, config, ok)]."""
    th = (ROOT / "lanes" / "qa" / "thresholds.md").read_text()
    cfg = (ROOT / "simulation" / "klipper" / "config" / "machine.cfg").read_text()
    m_th = re.search(r"^\| TH-H1 \|[^|]*\| \*\*(\d+(?:\.\d+)?) mm\*\*", th, re.M)
    probe = re.search(r"^\[probe\]\n(.*?)(?=^\[)", cfg, re.M | re.S)
    m_cfg = probe and re.search(r"^samples_tolerance:\s*(\d+(?:\.\d+)?)\s*$", probe.group(1), re.M)
    a = float(m_th.group(1)) if m_th else None
    b = float(m_cfg.group(1)) if m_cfg else None
    return [("samples_tolerance = TH-H1", a, b, a is not None and b is not None and abs(a - b) < 1e-9)]


# ---- check 6: pocket ids in the live documents (T-0227) ----------------------------------------------------------
# What is read: the documents a builder or a lane reads as current. ADRs carry a dated note instead (ADR-0021).
LIVE_DOCS = ("docs/interfaces/*.md", "human/bench/*.md", "lanes/qa/thresholds.md", "release/**/*.md")
# One id: digits, perhaps in bold, that are not a measurement (no decimal, no unit after them).
_N = (r"\**(\d{1,3})(?!\d)\**(?![\d.,]\d)"
      r"(?!\s*(?:mm|cm|°|%|s\b|min\b|h\b|×|x\b|times|cards?\b|kg|g\b|N\b|px|in\b|A\b|V\b|W\b))")
_LIST = _N + r"(?:\s*(?:,|and|or|to|–|/)\s*" + _N.replace("(\\d{1,3})", "\\d{1,3}") + r")*"
ID_RULES = (   # (rule, pattern, the role whose ids it may name)
    ("pocket", re.compile(r"\bpocket(?:s| ids?)?\s+" + _LIST, re.I), "wall"),
    ("tray", re.compile(r"\btrays?\s+" + _LIST, re.I), "trays"),
    ("scratch", re.compile(r"\bscratch pockets?\s+" + _LIST, re.I), "scratch"),
    ("bay", re.compile(r"\b(?:camera )?bay\s+" + _N, re.I), "bay"),
    # `station` also inside a name (`photo_station_frame`), and up to 80 characters on within the sentence
    ("station", re.compile(r"station[^.;]{0,80}?\b(?:pocket|position|over)\s+" + _N, re.I), "station"),
    # the old row-by-row numbering's own label ("19 along the wall", "2 and 20 along the wall"): no id may carry it
    ("old numbering", re.compile(r"\b(\d{1,2})(?:\s*(?:,|and)\s*\d{1,2})*\s+along the wall\b", re.I), "none"),
)


def pocket_roles():
    """The ids each role may have, from the firmware's config and ICD-01's pocket table: {role: set of ids}."""
    cfg = (ROOT / "simulation" / "klipper" / "config" / "machine.cfg").read_text()
    v = {k: int(n) for k, n in re.findall(r"(?m)^variable_(\w+):\s*(\d+)\s*$", cfg)}
    drawn_scratch = set(json.loads((ROOT / "docs" / "interfaces" / "ICD-01-wall.json").read_text())["roles"]["scratch"])   # T-0386
    return {"wall": set(range(1, v["wall_max"] * v["col_pockets"] * 2 * v["levels"] + 1)),
            "trays": set(range(v["tray_first"], v["tray_last"] + 1)),
            "scratch": drawn_scratch,
            "bay": {v["bay_pocket"]}, "station": {v["station_pocket"]}, "none": set()}


def pocket_ids():
    """Check 6. Returns [(file:line, rule, ids, allowed)] for each match that names an id outside its role.
    A range "a to b" is judged by its two ends."""
    roles, out = pocket_roles(), []
    files = sorted({f for g in LIVE_DOCS for f in ROOT.glob(g) if f.is_file()})
    for f in files:
        for n, line in enumerate(f.read_text(errors="replace").splitlines(), 1):
            for name, rx, role in ID_RULES:
                for m in rx.finditer(line):
                    tail = line[m.start(1):m.end()]
                    ids = [int(i) for i in re.findall(r"(?<![\d.])\d{1,3}(?![\d.]\d)", tail)]
                    bad = [i for i in ids if i not in roles[role]]
                    if bad:
                        out.append((f"{f.relative_to(ROOT)}:{n}", name, bad, sorted(roles[role])))
    return out


def skeleton_guides():
    out = []
    for g in ("ASSEMBLY.md", "SETUP.md", "USER_MANUAL.md"):
        p = ROOT / "release" / "guide" / g
        if p.exists() and re.search(r"(?im)^status:\s*skeleton|\bskeleton\b", p.read_text()[:600]):
            out.append(g)
    return out


# ---- check 7: bench marks copied from a script (T-0321) ------------------------------------------------------------
B002, THRESHOLDS = "human/bench/B-002-pick-rig.md", "lanes/qa/thresholds.md"
B006 = "human/bench/B-006-base-joint.md"           # the base joint (T-0531)
B007 = "human/bench/B-007-first-build.md"          # the first build (T-0481)
ICD04, STATES = "docs/interfaces/ICD-04-service-api.md", "software/service/STATE_MACHINE.md"      # the calibration's minutes (T-0576)
SETUP, MANUAL = "release/guide/SETUP.md", "release/guide/USER_MANUAL.md"
# script -> {name: expression in the script's own names}. `room(row)`: value less limit of a row of section_check.py,
# found by the words B-002 quotes it by, so a renamed row fails here as well.
MARK_SCRIPTS = {
    "lanes/fw/home_overtravel.py": {
        "gap": "GAP_AT_TRIP", "relief": "mech_relief()", "margin": "MARGIN_WANTED", "ot": "OT_MIN",
        "vmax": "max_speed()", "ceiling": "speed_ceiling()", "first": "SPEEDS['first approach']",
        "set_error": "RANGES['set_error'][1]",
        "stop": "{str(v): stop_distance(v, RANGES['mode_hz'][0], RANGES['rotor_steps'][1])['total'] "
                "for v in (10, 20, speed_ceiling())}"},
    "lanes/elec/scripts/cover_sensor.py": {
        "lift": "STATED_LIFT", "high": "GAP_TOL", "off": "MOVE_TOL", "gaps": "bench_gap(STATED_LIFT)", "gaps10": "bench_gap(10.0)",
        # every cover of the MVP wall: its kind, the magnet's centre along the reed from the reed's, the seated gap
        "covers": "[(n.rstrip('0123456789'), abs(m[0][0] - r[0]), "
                  "float(abs(np.dot(np.subtract(m[0], r), m[1])) - REED_D / 2 - MAG_T / 2)) for n, r, m in layout(3)[0]]"},
    "lanes/mech/section_check.py": {
        "wheel_x": "WHEEL_X", "wheel_od": "WHEEL_OD", "plate_t": "PLATE_READ_T", "slot": "GR_SLOT", "side": "KP_SIDE",
        "hole": "KP_HOLE", "edge": "GR_EDGE - GR_SCREW[1]", "screw_x": "GR_SCREW[0]", "play": "(GR_HOLE - 5.0 + KP_HOLE - 5.0) / 2",
        "spacer": "KIT_SPACER", "over_bar": "KIT_PLATE_Z[0] + 11.0", "bar": "RAIL", "cart_t": "CART_PLATE_Z[1] - CART_PLATE_Z[0]",
        "z_tol": "XH_PLATE_Z_TOL", "stem": "room('T-0336 stem beside the rear track wheels')",
        "rail_left": "room('rail left past the axle')", "pads": "room(\"pads on the straight of the plate's edge\")",
        "shelf": "room(\"T-0318 shelf to the plate's edge\")",
        "head": "room(\"screw's head on the plate round its 5.1 hole\")"},
    "lanes/qa/held_card_hang.py": {"any": "held(PASS, SHORT)", "level": "held(PASS_IF_LEVELS_REACH, 0.0)", "card": "CARD_T",
                                   "dz_max": "P.LEVEL_DZ_MAX_MM", "worst": "most_read(SHORT, DRIVE)", "whole": "most_read(SHORT, L.LIFT_TOL_MM)",
                                   "reach": "most_read(0.0, L.LIFT_TOL_MM)", "low": "LOW_OK", "stack": "L.STACK_WC"},
    "lanes/qa/cycle_time.py": {"full": "less_pump(*FULL)", "none": "less_pump(*NONE)", "worst": "worst()", "pass_": "TYPICAL_LESS_PUMP_S", "pass_worst": "WORST_S"},
    "lanes/mech/bin_placement.py": {"worst": "[max(placement(n)[i] for n in (0, 1)) for i in (3, 4, 5, 6)]", "max": "MAX_OFFSET"},
    "lanes/cad/magnet_pull.py": {"most": "MAX_LIFT_N", "off": "take_off_n()"},
}
# The calibration's figures (T-0531), read as text: `release checks` neither imports the twin nor runs a sweep. For ICD-03,
# {the words round the figures, with `#` for each: the names of the figures}; the words must stand there exactly once.
# Quoted on the pages and held by nothing, because no file has them but a sweep's output: TH-H5's 0.46 mm at sd 0.070 and
# 0.56 mm (3 builds) at give 0.9; every base-gap figure (2 of 24 at 0.35, 3 to 5 at 0.45, about 2.4 mm as drawn; at three
# columns 2 of 24 at 0.30); and that the tooth spacing does not start before 0.15 (0.12 was swept, JOINT_STOPS skips it).
ICD03, STOPS_FILE = "docs/interfaces/ICD-03-motion.md", "simulation/twin/test_calibration.py"
MARK_TEXTS = {
    ICD03: {
        "TH-H5's # mm is the line (lanes/qa/thresholds.md;": ("line",),
        "(lanes/qa/thresholds.md; # worst at 0.050)": ("worst",),
        "Where the # mm holds (worst of 200 walls,": ("bar",),
        "| Bellows give, unequal between walls | ±0.6 (#; #) |": ("give_service", "give_twin"),
        "after a first calibration | median # mm, 95th percentile #, worst of 200 #": ("median", "p95", "worst_first"),
        "| First calibration, MVP (three columns) | about # minutes,": ("min3",),
        "Two columns about # min, four about # (": ("min2", "min4"),
        "a four-column wall first stops at joints of # mm": ("drawn",),
    },
    STOPS_FILE: "JOINT_STOPS",
}
# Run in its own process, so a script's modules and paths never mix with this one's or a scratch copy's. Loaded, not
# run as main; section_check.py ends in sys.exit() when one of its own rows fails, and its figures still count here.
_READ_SCRIPT = """
import contextlib, importlib.util, io, json, sys
spec = importlib.util.spec_from_file_location("marks_source", sys.argv[1])
m = importlib.util.module_from_spec(spec)
sys.modules["marks_source"] = m
with contextlib.redirect_stdout(io.StringIO()):
    try:
        spec.loader.exec_module(m)
    except SystemExit:
        pass
def room(words):
    found = [r for r in m.rows if words in r[0]]
    if len(found) != 1:
        raise LookupError(f"{len(found)} rows called {words!r}")
    return found[0][1] - found[0][2]
m.room = room
print(json.dumps({k: eval(e, vars(m)) for k, e in json.loads(sys.argv[2]).items()}))
"""


def mark_values(script):
    """(the script's figures by name, None), or (None, why it gave none)."""
    if script in MARK_TEXTS:
        return text_values(script), None
    r = subprocess.run([sys.executable, "-c", _READ_SCRIPT, str(ROOT / script), json.dumps(MARK_SCRIPTS[script])],
                       capture_output=True, text=True)
    if r.returncode:
        return None, (r.stderr.strip().splitlines() or ["no output"])[-1]
    return json.loads(r.stdout), None


class Gone(str):
    """In place of a figure its source no longer has: what was looked for. A page that quotes it fails (T-0531)."""


def text_values(source):
    """The figures of a source of MARK_TEXTS, by name: as written in ICD-03, by (columns, joint) from JOINT_STOPS."""
    words = MARK_TEXTS[source]
    if words == "JOINT_STOPS":
        try:
            tables = [ast.literal_eval(n.value) for n in ast.parse((ROOT / source).read_text()).body
                      if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == words for t in n.targets)]
            return dict(tables[0]) if len(tables) == 1 else {}
        except (OSError, SyntaxError, TypeError, ValueError):      # nothing to read there: every count of it is gone
            return {}
    text = _page_part(source, "all") if (ROOT / source).exists() else ""
    out = {}
    for pattern, names in words.items():
        found = re.findall(_figures(pattern), text)
        got = found[0] if len(found) == 1 else [Gone(f"{pattern!r}, found {len(found)} times")] * len(names)
        out.update(zip(names, [got] if isinstance(got, str) else got))
    return out


def expected_marks(script, v):
    """[(mark, page, where on it, pattern, the figures its groups must read)] for one script's figures. In a pattern
    `#` stands for one figure; the text it is matched on has no `**` and single spaces (`_page_part`)."""
    if "home_overtravel" in script:
        less = v["gap"] - v["relief"] - v["margin"]                    # what set-up and overrun may use together
        at = {k: 1.0 - v["set_error"] - d for k, d in v["stop"].items()}    # the rig's worst gap from a 1.00 mm trip gap
        top = str(v["ceiling"])
        h6 = "row TH-H6"
        return [
            ("TH-H6 less the budget", THRESHOLDS, h6, "at least the set trip gap less # mm (# mm at a 1.00 mm trip gap)", [f"{less:.2f}", f"{1 - less:.2f}"]),
            ("TH-H6 less the budget", B002, h6, "at least the stack's thickness less # mm (# mm with a 1.00 mm stack", [f"{less:.2f}", f"{1 - less:.2f}"]),
            ("TH-H6 its sum", THRESHOLDS, h6, "# mm is what set-up and overrun together may use on the machine: # mm over the band at the trip, less # mm of ceiling relief under a bin (mech, T-0198), less the # mm wanted",
             [f"{less:.2f}", f"{v['gap']:.1f}", f"{v['relief']:.2f}", f"{v['margin']:.1f}"]),
            ("TH-H6 the lever's over-travel", THRESHOLDS, h6, "never below its set trip gap less # mm", [f"{v['ot']:.2f}"]),
            ("TH-H6 the lever's over-travel", B002, h6, "never below the stack's thickness less # mm", [f"{v['ot']:.2f}"]),
            ("homing speed ceiling", THRESHOLDS, h6, "a first approach of at most # mm/s (#)", [top, f"{v['vmax']:.2f}"]),
            ("homing speed ceiling", THRESHOLDS, h6, "# mm/s ceiling", [top]),
            ("homing speed ceiling", B002, "step 29b", "homing approach may be at most # mm/s (#, rounded down", [top, f"{v['vmax']:.2f}"]),
            ("homing speed ceiling", B002, "all", "# mm/s ceiling", [top]),
            ("the machine's first approach", B002, "step 29b", "the machine uses #.", [f"{v['first']:g}"]),
            ("mech's relief", B002, "step 29b", "mech's # mm relief", [f"{v['relief']:.2f}"]),
            ("step 29b (b)'s overrun", B002, "step 29b", "at worst # mm of the lever's #", [f"{v['stop']['20']:.2f}", f"{v['ot']:.2f}"]),
            ("TH-H6 what the model reads", THRESHOLDS, h6, "at 10 mm/s reads # on the rig, at the # mm/s ceiling #, and at (b)'s 20 mm/s #: under the mark, as a speed over the ceiling should be, with the lever still # mm short",
             [f"{at['10']:.2f}", top, f"{at[top]:.2f}", f"{at['20']:.2f}", f"{v['ot'] - v['stop']['20']:.2f}"]),
        ]
    if "cover_sensor" in script:
        backs = [c for c in v["covers"] if c[0] == "back"]
        lids = [c for c in v["covers"] if c[0] != "back"]
        n, last = len(lids), len(v["covers"])
        # one figure stands for every cover of a kind: the smallest gap that still shows the lift, rounded down because
        # the mark is "at most"; the covers of a kind must share their magnet's place and seated gap
        down = lambda key, pick: f"{math.floor(min(g for k, g in v[key].items() if pick(k)) * 10 + 1e-6) / 10:.1f}"
        lid15, back15 = (down("gaps", f) for f in (lambda k: k != "back", lambda k: k == "back"))
        lid10, back10 = (down("gaps10", f) for f in (lambda k: k != "back", lambda k: k == "back"))
        one = lambda group, i, more=0.0: "/".join(sorted({f"{c[i] + more:.1f}" for c in group}))
        place, place_b, seat, seat_b = one(lids, 1), one(backs, 1), one(lids, 2), one(backs, 2)
        stack, stack_b, high = one(lids, 2, v["high"]), one(backs, 2, v["high"]), f"{v['high']:.1f}"
        lift, v2 = f"{v['lift']:.0f}", "row TH-V2"
        return [
            ("TH-V2 opening gaps", THRESHOLDS, v2, "every opening gap ≤ # mm (lid) and ≤ # mm (back cover)", [lid15, back15]),
            ("TH-V2 opening gaps", THRESHOLDS, v2, "opening gap is at most # mm at a lid's place and # mm at a back cover's; a 10 mm lift, which ICD-02 does not claim, would need # and # mm", [lid15, back15, lid10, back10]),
            ("TH-V2 opening gaps", B002, v2, "every opening gap ≤ # mm for reeds 1 to # (lids) and ≤ # mm for # to # (back covers): then a cover lifted # mm is seen", [lid15, str(n), back15, str(n + 1), str(last), lift]),
            ("TH-V2 opening gaps", B002, v2, "≤ # and ≤ # mm would show a 10 mm lift", [lid10, back10]),
            ("TH-V2 the lift stated", THRESHOLDS, v2, "a cover lifted # mm opens its reed", [lift]),
            ("TH-V2 the lift stated", B002, "step 43", "Opening gap that still shows a # mm lift", [lift]),
            ("step 43's table, lids", B002, "step 43", "| 1 to # | the five lids: tower, three bins, cap | # mm | # mm (# mm as drawn + # high) | # mm or less |", [str(n), place, stack, seat, high, lid15]),
            ("step 43's table, back covers", B002, "step 43", "| # to # | the three back covers | # mm (over the end) | # mm (# mm as drawn + # high) | # mm or less |", [str(n + 1), str(last), place_b, stack_b, seat_b, high, back15]),
            ("TH-V2 the magnet's place", THRESHOLDS, v2, "a lid's, # mm from the reed's middle; three as a back cover's, # mm", [place, place_b]),
            ("TH-V2 the seated stacks", THRESHOLDS, v2, "seated gap plus # mm (# mm a lid, # mm a back cover) with the magnet # mm off", [high, stack, stack_b, f"{v['off']:.0f}"]),
            ("TH-V2 the seated stacks", THRESHOLDS, v2, "every closing gap ≥ # and ≥ # mm", [stack, stack_b]),
            ("TH-V2 the seated stacks", THRESHOLDS, v2, "the drawn gaps (# mm: magnet face", [seat]),
            ("TH-V2 the seated stacks", THRESHOLDS, v2, "under the landing face; # mm at a back cover) plus the # mm high", [seat_b, high]),
            ("TH-V2 the seated stacks", B002, v2, "at least the reed's seated stack (# or # mm)", [stack, stack_b]),
            ("TH-V2 the seated stacks", B002, v2, "at its seated stack (# mm for 1 to #, # mm for # to #) with its magnet # mm off", [stack, str(n), stack_b, str(n + 1), str(last), f"{v['off']:.0f}"]),
        ]
    if "held_card_hang" in script:
        any_, level, dz, p16 = f"{v['any']:.1f}", f"{v['level']:.1f}", f"{v['dz_max']:.1f}", "row TH-P16"
        both = "≤ # mm every card. Over # and up to # mm: passes only on a machine whose calibration left every level's offset under # mm"
        return [
            ("TH-P16 the two marks", THRESHOLDS, p16, both, [any_, any_, level, dz]),
            ("TH-P16 the two marks", B002, p16, both, [any_, any_, level, dz]),
            ("TH-P16 the two marks", B002, "step 38", "# mm or less: passes on any machine", [any_]),
            ("TH-P16 the two marks", B002, "step 38", "Over # and up to # mm", [any_, level]),
            ("TH-P16 the card's own thickness", B002, "step 38", "the card's own # mm", [f"{v['card']:.1f}"]),
            ("TH-P16 the room", THRESHOLDS, p16, "room for a reading of # mm (# with the whole ±0.5 mm of lift)", [f"{v['worst']:.2f}", f"{v['whole']:.2f}"]),
            ("TH-P16 the room", THRESHOLDS, p16, "at most # mm lower than column 0 it is #", [f"{v['low']:.2f}", f"{v['reach']:.2f}"]),
            ("TH-P16 closed by level_cal", B007, p16, "under # mm: a held card may hang # mm; otherwise # mm", [dz, level, any_]),
            ("TH-P16 closed by level_cal", B007, "all", "Every level's `dz` is under # mm", [dz]),
            ("TH-P16 closed by level_cal", B007, "all", "accepts a card that hangs up to # mm in B-002 step 38, one that does not only up to # mm", [level, any_]),
            ("TH-F5 the tower's lid", THRESHOLDS, "row TH-F5", "at most # mm either way", [f"{v['stack']:.1f}"]),
            ("TH-F5 the tower's lid", THRESHOLDS, "row TH-F5", "under the # mm TH-P16's second mark needs", [f"{v['low']:.2f}"]),
            ("TH-F5 the tower's lid", B007, "row TH-F5", "at most # mm either way", [f"{v['stack']:.1f}"]),
            ("TH-F5 the tower's lid", B007, "all", "At most # mm either way", [f"{v['stack']:.1f}"]),
            ("TH-F5 the tower's lid", B007, "all", "Up to # mm lower is what step 3.3 hopes for", [f"{v['low']:.2f}"]),
        ]
    if "cycle_time" in script:
        full, none, t4 = f"{v['full']:.1f}", f"{v['none']:.1f}", "row TH-T4"
        typical, worst = f"{v['pass_']:.1f}", f"{v['pass_worst']:.0f}"
        return [
            ("TH-T4 the marks", THRESHOLDS, t4, "typical ≤ # s; worst ≤ # s | typical", [typical, worst]),
            ("TH-T4 the marks", B002, t4, "typical less the pump ≤ # s; worst ≤ # s", [typical, worst]),
            ("TH-T4 the configured speeds", THRESHOLDS, t4, "take # s with 100 cards in the two pockets and # s with one", [full, none]),
            ("TH-T4 the configured speeds", THRESHOLDS, t4, "taken again (4.3 s each; about one touch in 14 at TH-H2's noise) is # s", [f"{v['worst']:.1f}"]),
            ("TH-T4 the configured speeds", THRESHOLDS, "row TH-P7", "on top of the lift rig's # s", [full]),
            ("TH-T4 the configured speeds", B002, "step 12", "About # s is expected with 100 cards, # with nearly empty pockets", [full, none]),
            ("TH-T4 the marks", B002, "step 12", "a figure over # s means", [typical]),
        ]
    if "bin_placement" in script:
        (x, y), (rx, ry) = (f"{w:.1f}" for w in v["worst"][:2]), (f"{w:.2f}" for w in v["worst"][2:])
        return [
            ("TH-F13 a pocket's offset", THRESHOLDS, "row TH-F13", "±# mm along X, ±# mm along Y", [x, y]),
            ("TH-F13 a pocket's offset", THRESHOLDS, "row TH-F13", "worst case; # and # root-sum-square. The firmware takes #", [rx, ry, f"{v['max']:.1f}"]),
            ("TH-F13 a pocket's offset", B007, "row TH-F13", "within ±# mm and ±# mm", [x, y]),
            ("TH-F13 a pocket's offset", B007, "all", "The largest `dx` is within ±# mm and the largest `dy` within ±# mm", [x, y]),
            ("TH-F13 a pocket's offset", B007, "all", "; about # and # is expected", [rx, ry]),
            ("TH-F13 a pocket's offset", B007, "all", "The machine works up to # mm", [f"{v['max']:.1f}"]),
        ]
    if "magnet_pull" in script:
        most, off = f"{v['most']:.0f}", [f"{v['off'][k]:.1f}" for k in ("lid plate", "tower lid", "cap lid")]
        return [
            ("TH-V1 (b) lifting a lid", THRESHOLDS, "row TH-V1", "(b) at most # N", [most]),
            ("TH-V1 (b) lifting a lid", THRESHOLDS, "row TH-V1", "lift at # N (a bin's), # N (the lift tower's) and # N (the end cap's)", off),
            ("TH-V1 (b) lifting a lid", B007, "all", "comes up at # N or less", [most]),
            ("TH-V1 (b) lifting a lid", B007, "all", "Drawn: # N a bin's lid, # N the lift tower's, # N the end cap's", off),
            ("TH-V1 (b) lifting a lid", B007, "row TH-V1 (b)", "# N, 1.5 kg, or less each", [most]),
        ]
    if script == ICD03:
        def about(names, work, digits):          # a figure worked out of the source's, or the one of them that is gone
            got = [v[n] for n in names]
            return next((g for g in got if isinstance(g, Gone)), None) or f"{work(*map(float, got)):.{digits}f}"
        give = about(("give_service", "give_twin"), max, 2)                 # the worse of the two jobs
        min2, min3, min4 = (about((n,), float, 0) for n in ("min2", "min3", "min4"))
        more = about(("min3", "min4"), lambda a, b: b - a, 0)
        # T-0576: the words round the figures are the live sentence's. ICD-04's dated change log gives the same three in other
        # words ("... since T-0516's search (2a, `calibration_lost`): about ..."); it is history and is not held.
        wall, runs = "minutes to calibrate a wall of 2, 3 and 4 columns", "takes about #, # or # minutes at two, three or four columns"
        expect = "Expect about # minutes with two columns, # with three and # with four"
        h5, page5 = "row TH-H5", "≤ # mm each: # mm is the line calibration rests on (ICD-03 section 6 (b);"
        return [
            ("TH-H5 the line", THRESHOLDS, h5, "≤ # mm pass", [v["line"]]),
            ("TH-H5 the line", THRESHOLDS, h5, "# mm sd is the line calibration rests on", [v["line"]]),
            ("TH-H5 the line", B002, h5, page5, [v["line"]] * 2),
            ("TH-H5 the worst pocket", THRESHOLDS, h5, "the worst pocket is # mm out at touch sd 0.050", [v["worst"]]),
            ("TH-H5 the worst pocket", THRESHOLDS, h5, "against the # mm budget", [v["bar"]]),
            ("TH-H5 the worst pocket", B002, h5, "worst pocket # mm of 200 builds at 0.050, 0.46 at 0.070, against # `", [v["worst"], v["bar"]]),
            ("TH-H5 the bar", THRESHOLDS, h5, "leaves no pocket of 200 simulated builds over # mm", [v["bar"]]),
            ("TH-H5 the bar", B002, h5, "leaves no pocket over # mm in 200 builds", [v["bar"]]),
            ("TH-H5 the give", THRESHOLDS, h5, "Unequal give of ±0.6 mm holds # mm (#)", [v["bar"], give]),
            ("TH-J2d a wall as drawn", THRESHOLDS, "row TH-J2d", "on a wall as drawn at # (`test_calibration.py`)", [v["drawn"]]),
            ("TH-J2d a wall as drawn", B006, "row **Tooth spacing**", "# mm on a wall as drawn", [v["drawn"]]),
            ("TH-J2d a wall as drawn", B006, "row **s = M_P", "# on a wall as drawn", [v["drawn"]]),
            ("TH-C1 what calibration leaves", THRESHOLDS, "row TH-C1", "worst pocket # mm at the 95th percentile, about # min for the MVP", [v["p95"], min3]),
            ("TH-F12 how long", THRESHOLDS, "row TH-F12", "the simulated job takes about # min", [min3]),
            ("TH-F12 how long", THRESHOLDS, "row TH-F12", "A fourth column adds about # min (about # in all)", [more, min4]),
            ("TH-F12 how long", B007, "all", "up to three columns, where about # is expected. A fourth column adds about #, so", [min3, more]),
            ("TH-F12 how long", B007, "all", "26 or less, with about # expected", [min4]),
            *((wall, page, "all", words, [min2, min3, min4]) for page, words in ((ICD04, runs), (STATES, runs), (SETUP, expect), (MANUAL, expect))),
        ]
    if script == STOPS_FILE:
        def stops(columns, joint):               # the count, or that the table has no such case
            return str(v[columns, joint]) if (columns, joint) in v else Gone(f"JOINT_STOPS[{columns}, {joint}]")

        def pair(columns, joint, rank=False):    # with every joint long, then short; or the smaller first
            two = [stops(columns, joint), stops(columns, -joint)]
            return sorted(two, key=int) if rank and not any(isinstance(t, Gone) for t in two) else two

        def both(columns, joint):                # where a page gives one count for the two signs
            two = pair(columns, joint, True)
            return next((t for t in two if isinstance(t, Gone)), None) or (two[0] if two[0] == two[1] else " to ".join(two))

        def start(columns):                      # the smallest joint of the table that stops more walls than no joint error
            none = v.get((columns, 0.0))
            over = [abs(j) for (n, j), count in v.items() if n == columns and none is not None and count > none]
            return f"{min(over):.2f}" if over else Gone(f"a joint in JOINT_STOPS that stops more than none does, {columns} columns")
        none4, none3, at4, at3 = stops(4, 0.0), stops(3, 0.0), both(4, 0.15), both(3, 0.15)
        c, d, s7 = "TH-J2c no joint error", "TH-J2d the joints", "JOINT_STOPS in ICD-03"
        return [
            (c, THRESHOLDS, "row TH-J2c", "0.35 mm a joint (2 of 24 against #)", [none4]),
            (c, B006, "row **Base gap**", "against # of 24 with no joint error", [none4]),
            (d, THRESHOLDS, "row TH-J2d", "at # mm a joint (# of 24 against #), # to # of 24 at ADR-0027's 0.45", [start(4), at4, none4, *pair(4, 0.45, True)]),
            (d, THRESHOLDS, "all", "(tooth spacing # of 24 at # mm; base gap 2 of 24 at 0.30, from # with no joint error)", [at3, start(3), none3]),
            (d, B006, "row **Tooth spacing**", "# mm a joint on built walls (# of 24 stop, against # with no joint error)", [start(4), at4, none4]),
            (d, B006, "all", "`JOINT_STOPS`, # and # of 24 at ±0.45 mm", pair(4, 0.45)),
            (d, B006, "all", "stops calibration on # or # of 24 four-column walls", pair(4, 0.45, True)),
            (d, B006, "row **s = M_P", "starts to stop at #;", [start(4)]),
            (d, B006, "all", "with perfect joints (0.35 and # mm, table above)", [start(4)]),
            (d, B006, "all", "for both together is # or # of 24 stopped walls", pair(4, 0.45, True)),
            (d, B006, "all", "at 0.30 mm (2 of 24, from #), tooth spacing at # mm (# of 24)", [none3, start(3), at3]),
            (s7, ICD03, "all", "on # and # of 24 at four columns (# and # of 24 at three, # and # at two)", pair(4, 0.45) + pair(3, 0.45) + pair(2, 0.45)),
            (s7, ICD03, "all", "(at ±0.15 the four-column wall stops on # of 24 either way)", [at4]),
            (s7, ICD03, "all", "# and # of 24 stop with every joint at ±0.45", pair(3, 0.45)),
        ]
    edge, wheels = f"{v['edge']:.1f}", f"{v['wheel_x']:.1f}"
    under, over = v["over_bar"] + v["bar"], v["over_bar"] + v["bar"] + v["cart_t"]
    tol, s45 = v["z_tol"], "step 45"
    return [
        ("step 45 (a) the wheels' places", B002, s45, "take the average. # mm each expected. Measure a wheel's diameter too (# expected)", [wheels, f"{v['wheel_od']:.1f}"]),
        ("step 45 (a) the wheels' places", B002, "row — | Step 45 (a)", "each # to # mm, and the gap ≥ # mm",
         [f"{v['wheel_x'] - v['stem']:.2f}", f"{v['wheel_x'] + v['rail_left']:.1f}", f"{2 * (v['wheel_x'] - v['stem']) - v['wheel_od']:.1f}"]),
        ("step 45 (b) the plate's thickness", B002, s45, "Thickness, at three places: # mm expected", [f"{v['plate_t']:.1f}"]),
        ("step 45 (b) the plate's thickness", B002, s45, "1.5 of gap, # of plate", [f"{v['cart_t']:.1f}"]),
        ("step 45 (b) the bridge's slot", B002, "row — | Step 45 (b)", "the bridge's slot is # (`GR_SLOT`", [f"{v['slot']:.1f}"]),
        ("step 45 (b) the bridge's slot", B002, "row — | Step 45 (b)", "`GR_SLOT` to the reading + #", [f"{v['slot'] - v['plate_t']:.1f}"]),
        ("step 45 (b) the plate's side", B002, s45, "or # (the drawing)", [f"{v['side']:.1f}"]),
        ("step 45 (b) the plate's side", B002, "row — | Step 45 (b)", "Side # to # mm", [f"{v['side'] - 2 * v['pads']:.1f}", f"{v['side'] + 2 * v['shelf']:.1f}"]),
        ("step 45 (c) the screw's hole", B002, s45, "Its diameter (# expected), and from the rear edge to its centre (to its near side, plus half its diameter): # mm expected", [f"{v['hole']:.1f}", edge]),
        ("step 45 (c) the screw's hole", B002, s45, "midway between the two rear wheel holes and # mm in from the rear edge", [edge if abs(v["screw_x"]) < 1e-9 else "not midway"]),
        ("step 45 (c) the screw's hole", B002, s45, "drill one # mm hole", [f"{v['hole']:.1f}"]),
        ("step 45 (c) the screw's hole", B002, "row — | Step 45 (c)", "diameter ≤ # mm", [f"{v['hole'] + 2 * v['head']:.1f}"]),
        ("step 45 (c) the screw's hole", B002, "row — | Step 45 (c)", "# to # mm from the edge: the screw's play in its two holes is # (",
         [f"{v['edge'] - v['play']:.2f}", f"{v['edge'] + v['play']:.2f}", f"{v['play']:.2f}"]),
        ("step 45 (d) on the bar", B002, s45, "between the two rear wheels: # mm expected", [f"{2 * v['wheel_x'] - v['wheel_od']:.1f}"]),
        ("step 45 (d) on the bar", B002, s45, "the kit's # mm spacers should give # mm", [f"{v['spacer']:.0f}", f"{v['over_bar']:.1f}"]),
        ("step 45 (d) on the bar", B002, "row — | Step 45 (d): gap", "record only: # mm expected", [f"{v['over_bar']:.1f}"]),
        ("step 45 (d) the plate's edge", B002, s45, "without play. # and # mm expected", [f"{under:.1f}", f"{over:.1f}"]),
        ("step 45 (d) the plate's edge", B002, s45, "only # mm of height away", [f"{tol:.1f}"]),
        ("step 45 (d) the plate's edge", B002, "row — | Step 45 (d): the cart plate's left edge", "# to # and # to # mm, that is within ±# of where",
         [f"{under - tol:.1f}", f"{under + tol:.1f}", f"{over - tol:.1f}", f"{over + tol:.1f}", f"{tol:.1f}"]),
    ]


def _page_part(page, where):
    """The part of a page a mark stands in, without `**` and with single spaces: `all`, `row X` (every table row that
    starts `| X`) or `step N` (from its number to the next step, table row group, heading or `Added by` line)."""
    text = (ROOT / page).read_text()
    kind, _, name = where.partition(" ")
    if kind == "row":
        text = "\n".join(line for line in text.splitlines() if re.match(rf"\| {re.escape(name)}(?!\w)", line))
    elif kind == "step":
        m = re.search(rf"^ *{name}\. (?:.*\n)(?:(?! *\d+[a-z]?\. |#|Added by).*\n)*", text, re.M)
        text = m.group(0) if m else ""
    return re.sub(r"\s+", " ", text.replace("**", ""))


def _figures(pattern):
    """The regular expression of a pattern: `#` is one figure, and a leading `#` is a whole one."""
    return r"(?<![\d.])" * pattern.startswith("#") + re.escape(pattern).replace(r"\#", r"(\d+(?:\.\d+)?)")


def _judge(text, pattern, want):
    """None when every place the pattern is found reads `want`, or what is wrong."""
    gone = [w for w in want if isinstance(w, Gone)]
    if gone:
        return f"the page quotes {pattern!r}, and its source no longer has {'; '.join(gone)}"
    found = [m.groups() for m in re.finditer(_figures(pattern), text)]
    if not found:
        return f"not found on the page: {pattern!r}"
    wrong = [f for f in found if list(f) != want]
    return f"page {', '.join(wrong[0])}; source {', '.join(want)}" if wrong else None


def bench_marks(scripts=(*MARK_SCRIPTS, *MARK_TEXTS), values=None):
    """Check 7: [(mark, page and place, script, None or what is wrong)]; a script that gives no figures is one row.
    `values`: {script: its figures}, when they are in hand (the self-test; a run of all three takes about 10 s)."""
    out = []
    for script in scripts:
        v, why = (values[script], None) if values else mark_values(script)
        if why:
            out.append(("every mark", B002, script, f"the script gave no figures: {why}"))
            continue
        out += [(name, f"{page} {where}", script, _judge(_page_part(page, where), pattern, want))
                for name, page, where, pattern, want in expected_marks(script, v)]
    return out


def check_assumed():
    """Check 1, printed. True when it fails."""
    assumed = assumed_values()
    settled, old, bad, gone = judge_assumed(assumed)
    print(f"## 1. Assumed values under release/, to be settled before the release: {len(assumed)} tags")
    for f, n in sorted(Counter(f for f, _, _ in assumed).items()):
        print(f"  {f}: {n}")
    for name, items in [*((f"settled by {n}", i) for n, i in settled.items()),
                        (f"what settles it is not said (older than the rule; {len(old)} of {BASELINE['assumed']} left)", old)]:
        print(f"  {name}:")
        for f, line, tag in items:
            print(f"    {f}:{line} ({step_of(f, line)}) {tag}")
    for f, tag, n in gone:
        print(f"  gone, so its row in OLD_TAGS can go too, with the number in BASELINE: {n} x {f} {tag}")
    for f, line, tag, problem in bad:
        print(f"  FAIL: {f}:{line} ({step_of(f, line)}) {tag} {problem}. Write it where the figure is used, in this form: "
              "[assumed: what; settled by B-006], or by T-nnnn, or by the first build")
    in_table = sum(sum(t.values()) for t in OLD_TAGS.values())
    if in_table != BASELINE["assumed"]:
        print(f"  FAIL: OLD_TAGS holds {in_table} tags and BASELINE says {BASELINE['assumed']}: they move together, and only down")
    return bool(bad) or in_table != BASELINE["assumed"]


def main():
    failed = False

    failed |= check_assumed()

    unknown, source = unknown_ids()
    print(f"\n## 2. Part IDs under release/ and human/bench/ with no register row: {len(unknown)} "
          f"(baseline {', '.join(sorted(BASELINE['unknown_ids']))}; P- IDs read from {source})")
    for pid, places in unknown.items():
        print(f"  {pid}: {', '.join(places)}")
    new = sorted(set(unknown) - BASELINE["unknown_ids"])
    if new:
        print(f"FAIL: unknown IDs not in the baseline: {', '.join(new)}")
        failed = True

    problems = task_records()
    print(f"\n## 3. Task records (finding, run log, unique run id): {len(problems)} problem(s); "
          f"{len(EXCEPTIONS)} tasks and {len(SHARED_RUN_IDS)} shared run ids excepted")
    for p in problems:
        print(f"  FAIL: {p}")
    failed |= bool(problems)

    print("\n## 4. Order point, ADR-0023 OP-8 to OP-11 (reported, never fails; all fourteen: meta/order_point.py)")
    for line, state, why in order_point(skeleton_guides()):
        print(f"  {line}: {state.upper() if state == NOT else state} — {why}")

    print("\n## 5. Ties between a threshold and the firmware (T-0161)")
    for name, a, b, ok in ties():
        print(f"  {'ok' if ok else 'FAIL'}: {name}: thresholds.md {a} mm, machine.cfg {b} mm")
        failed |= not ok

    print("\n## 6. Pocket ids in the live documents, by column (T-0227; ICD-01 section 2)")
    roles = pocket_roles()
    print(f"  from machine.cfg and ICD-01-wall.json: ids 1 to {max(roles['wall'])}, station {sorted(roles['station'])}, "
          f"bay {sorted(roles['bay'])}, trays {sorted(roles['trays'])}, scratch {sorted(roles['scratch'])}")
    bad = pocket_ids()
    for where, name, ids, allowed in bad:
        span = (f"1 to {allowed[-1]}" if name == "pocket" else ", ".join(map(str, allowed)) if allowed
                else "none: write the id by column")
        print(f"  FAIL: {where}: {name} {', '.join(map(str, ids))} (allowed {span})")
    print(f"  {len(bad)} wrong")
    failed |= bool(bad)

    print("\n## 7. Bench marks against the scripts, the ICD and the test table they come from (T-0321, T-0531)")
    marks = bench_marks()
    for script, n in Counter(script for _, _, script, _ in marks).items():
        print(f"  {script}: {n} places read")
    for name, place, script, wrong in marks:
        if wrong:
            print(f"  FAIL: {name} ({place}): {wrong} [{script}]")
            failed = True

    print("\nresult: " + ("FAIL" if failed else "ok"))
    return 1 if failed else 0


def self_test_marks(tmp):
    """T-0321: every mark of check 7 turns red when its figure or its wording changes on the page, and when its script moves."""
    scripts = [s for s in MARK_SCRIPTS if "home_overtravel" in s or "held_card_hang" in s or "bin_placement" in s or importlib.util.find_spec("numpy")]
    if len(scripts) < len(MARK_SCRIPTS):
        print("NOT TESTED here, no numpy: check 7's marks from cover_sensor.py, section_check.py and magnet_pull.py (`release checks` has it)")
    small = len(scripts) < len(MARK_SCRIPTS)
    scripts += MARK_TEXTS
    # the page: each figure of each mark changed in turn, then its words
    values = {}
    for script in scripts:
        v, why = mark_values(script)
        values[script] = v
        assert v, why
        for name, page, where, pattern, want in expected_marks(script, v):
            text = _page_part(page, where)
            assert _judge(text, pattern, want) is None, (name, page, where, _judge(text, pattern, want))
            for i in range(len(want)):
                parts = pattern.split("#")
                real_words = "".join(p + w for p, w in zip(parts, [*want, ""]))
                planted = [*want[:i], want[i] + "7", *want[i + 1:]]
                bad = text.replace(real_words, "".join(p + w for p, w in zip(parts, [*planted, ""])), 1)
                assert bad != text and _judge(bad, pattern, want), (name, where, i)
            assert "not found" in _judge(text.replace(real_words, ""), pattern, want), (name, where)

    def red():
        return {(name, place.split()[0]) for name, place, _, wrong in bench_marks(scripts, values) if wrong}

    # the files themselves, end to end: the criteria's own faults, one on each page
    wall = "minutes to calibrate a wall of 2, 3 and 4 columns"
    assert red() == set(), red()
    for page, old, new, name in (
            (THRESHOLDS, "gap less 0.43 mm** (0.57", "gap less 0.45 mm** (0.55", "TH-H6 less the budget"),
            (B002, "at most **12 mm/s**", "at most **15 mm/s**", "homing speed ceiling"),
            (B002, "| **≤ 1.2 mm every card.** Over 1.2", "| **≤ 1.5 mm every card.** Over 1.5", "TH-P16 the two marks"),
            (B007, "within **±2.3 mm** and", "within **±2.5 mm** and", "TH-F13 a pocket's offset"),
            (B002, "**14.6 mm** or less", "**14.0 mm** or less", "step 43's table, lids"),
            (THRESHOLDS, "(back cover), every closing gap ≥ 1.6", "(back cover), every closing gap ≥ 1.4", "TH-V2 the seated stacks"),
            (B002, "centre (to its near side, plus half its diameter): **12.9 mm**", "centre (to its near side, plus half its diameter): **10.4 mm**", "step 45 (c) the screw's hole"),
            (B002, "at three places: **3.0 mm**", "at three places: **6.0 mm**", "step 45 (b) the plate's thickness"),
            # T-0531: what T-0288 and T-0522 found stale by hand
            (THRESHOLDS, "0.42 mm out at touch sd 0.050", "0.44 mm out at touch sd 0.050", "TH-H5 the worst pocket"),
            (B002, "worst pocket 0.42 mm of 200", "worst pocket 0.44 mm of 200", "TH-H5 the worst pocket"),
            (THRESHOLDS, "16 to 17 of 24 at ADR-0027's", "18 to 18 of 24 at ADR-0027's", "TH-J2d the joints"),
            (B006, "starts to stop at 0.15;", "starts to stop at 0.12;", "TH-J2d the joints"),
            # T-0576: what T-0523 had to correct by hand, one of the three times on each page
            (ICD04, "takes about 10, 16 or 22 minutes", "takes about 9, 16 or 22 minutes", wall),
            (STATES, "takes about 10, 16 or 22 minutes", "takes about 10, 14 or 22 minutes", wall),
            (SETUP, "16 with three and 22 with four", "16 with three and 19 with four", wall),
            (MANUAL, "16 with three and 22 with four", "14 with three and 22 with four", wall)):
        if small and not any(w in name for w in ("TH-H6", "homing", "TH-P16", "TH-F13", "TH-H5", "TH-J2", wall)):
            continue
        f = tmp / page
        was = f.read_text()
        assert was.count(old) == 1, (page, old, was.count(old))
        f.write_text(was.replace(old, new))
        assert red() == {(name, page)}, (name, red())
        f.write_text(was)
    # T-0576: ICD-04's dated change log keeps the times of its day, and cannot stand in for the sentence itself
    f = tmp / ICD04
    was, log = f.read_text(), "`calibration_lost`): about 10, 16 or 22 minutes"
    assert was.count(log) == 1, was.count(log)
    f.write_text(was.replace(log, log.replace("10, 16 or 22", "9, 12 or 19")))
    assert red() == set(), red()
    f.write_text(was.replace("which takes about 10, 16 or 22 minutes", "which takes a while"))
    assert red() == {(wall, ICD04)}, red()
    f.write_text(was)
    # the scripts: one constant moved, the pages left as they are; what must turn red
    for script, constant, value, names in (
            ("lanes/fw/home_overtravel.py", "MARGIN_WANTED", "0.15", {"TH-H6 less the budget", "homing speed ceiling"}),
            ("lanes/elec/scripts/cover_sensor.py", "MAG_OFFSET", "4.0", {"TH-V2 opening gaps", "TH-V2 the magnet's place", "step 43's table, lids"}),
            ("lanes/elec/scripts/cover_sensor.py", "LID_SENSE_REC", "0.6", {"TH-V2 the seated stacks", "step 43's table, lids"}),
            ("lanes/mech/section_check.py", "KP_COL", "18.0", {"step 45 (c) the screw's hole"}),
            ("lanes/mech/section_check.py", "PLATE_READ_T", "4.0", {"step 45 (b) the plate's thickness", "step 45 (b) the bridge's slot"})):
        if script not in scripts:
            continue
        f = tmp / script
        was = f.read_text()
        now, n = re.subn(rf"(?m)^({constant} *= *)[^#\n]*", rf"\g<1>{value}  ", was)
        assert n == 1, (script, constant, n)
        f.write_text(now)
        got = {name for name, _, _, wrong in bench_marks([script]) if wrong}
        assert names <= got, (constant, names - got)
        f.write_text(was)
    # T-0531, the sources read as text: a figure moved turns every page that quotes it red, and so does a figure that is gone
    h5 = {("TH-H5 the worst pocket", THRESHOLDS), ("TH-H5 the worst pocket", B002)}
    joints = {("TH-J2d the joints", THRESHOLDS), ("TH-J2d the joints", B006), ("JOINT_STOPS in ICD-03", ICD03)}
    none = {("TH-J2c no joint error", THRESHOLDS), ("TH-J2c no joint error", B006), ("TH-J2d the joints", THRESHOLDS), ("TH-J2d the joints", B006)}
    times = {(wall, page) for page in (ICD04, STATES, SETUP, MANUAL)}                                 # T-0576
    f12 = {("TH-F12 how long", THRESHOLDS), ("TH-F12 how long", B007)}
    for source, old, new, want, gone in (
            (ICD03, "Two columns about 10 min", "Two columns about 11 min", times, False),
            (ICD03, "about **16 minutes**, about", "about **17 minutes**, about", times | f12 | {("TH-C1 what calibration leaves", THRESHOLDS)}, False),
            (ICD03, "four about 21.7 (", "four about 23.1 (", times | f12, False),
            (ICD03, "Two columns about 10 min, four about 21.7 (", "Two and four columns: see (", times | f12, True),
            (ICD03, "0.42 worst at 0.050", "0.44 worst at 0.050", h5, False),
            (ICD03, "0.42 worst at 0.050", "the worst is in finding T-0522", h5, True),
            (STOPS_FILE, "(4, 0.45): 16", "(4, 0.45): 18", joints, False),
            (STOPS_FILE, "(4, 0.45): 16, ", "", joints, True),
            (STOPS_FILE, "(4, 0.0): 1", "(4, 0.0): 0", none, False),
            (STOPS_FILE, "\nJOINT_STOPS = {", "\nJOINTS_THAT_STOP = {", joints | none, True)):
        f = tmp / source
        was = f.read_text()
        assert was.count(old) == 1, (source, old, was.count(old))
        f.write_text(was.replace(old, new))
        got = [(name, place.split()[0], wrong) for name, place, _, wrong in bench_marks(MARK_TEXTS) if wrong]
        assert {g[:2] for g in got} == want, (old, new, got)
        assert any("no longer has" in g[2] for g in got) == gone, (old, new, got)
        f.write_text(was)
    # a script that will not load, or no longer has a name the marks need, is a failure and not a skip
    f = tmp / "lanes/fw/home_overtravel.py"
    was = f.read_text()
    for broken in (was.replace("def speed_ceiling", "def ceiling_of"), "def (:\n"):
        f.write_text(broken)
        assert [m[0] for m in bench_marks([str(f.relative_to(tmp))])] == ["every mark"]
    f.write_text(was)


def self_test():
    """The checks must catch what they claim to: a new bare assumed tag, a new unknown ID, a task with no finding."""
    global ROOT
    import shutil
    import tempfile
    real = ROOT
    tmp = Path(tempfile.mkdtemp())
    for d in ("release", "human/bench", "docs/decisions", "tasks", "lanes", "sync/runs", "meta", "human",
              "simulation/klipper/config", "docs/interfaces", "simulation/twin", "cad"):
        if (real / d).exists() and not (tmp / d).exists():
            shutil.copytree(real / d, tmp / d)
    (tmp / "demo").mkdir()
    shutil.copy(real / COMPONENTS, tmp / COMPONENTS)
    (tmp / STATES).parent.mkdir(parents=True)
    shutil.copy(real / STATES, tmp / STATES)
    (tmp / ".github" / "workflows").mkdir(parents=True)
    shutil.copy(real / ".github" / "workflows" / "cad.yml", tmp / ".github" / "workflows" / "cad.yml")     # OP-9
    ROOT = tmp
    try:
        base_a, base_u = len(assumed_values()), len(unknown_ids()[0])
        g = tmp / "release" / "guide" / "ASSEMBLY.md"
        g.write_text(g.read_text() + "\nA new figure, 3 mm [assumed], with S-999 and P-998.\n")
        assert len(assumed_values()) == base_a + 1, "a new [assumed] was not counted"
        assert set(unknown_ids()[0]) >= {"S-999", "P-998"}, "a new unknown ID was not found"
        assert len(unknown_ids()[0]) == base_u + 2
        # T-0394: a bare tag fails wherever it stands; one that says what settles it passes, and is listed by place
        bad = judge_assumed(assumed_values())[2]
        assert [(f, t) for f, _, t, _ in bad] == [("release/guide/ASSEMBLY.md", "[assumed]")], bad
        guide = (real / "release" / "guide" / "ASSEMBLY.md").read_text()

        def judged(text):
            g.write_text(text)
            settled, _, bad, gone = judge_assumed(assumed_values())
            return settled, [p for *_, p in bad], gone
        step = "\n### Step 99.1 · Push the clip in\n\n- **Check:** It stops 3 mm inside the edge `%s`.\n"
        _, bad, gone_now = judged(guide)      # rows whose tag has gone since stand in no case's way
        assert not bad, bad
        settled, bad, gone = judged(guide + step % "[assumed: 3 mm; settled by B-006]")
        assert not bad and gone == gone_now, (bad, gone)
        f, line, tag = [p for p in settled["B-006"] if p[0] == "release/guide/ASSEMBLY.md"][-1]      # the manual may name B-006 too (T-0509)
        assert tag == "[assumed: 3 mm; settled by B-006]" and step_of(f, line) == "Step 99.1", (tag, step_of(f, line))
        for tag, names in (("[assumed; settled by the first build]", ["the first build"]), ("[assumed; settled by T-0394]", ["T-0394"]),
                           ("[derived from assumed: ICD-02 section 8;\n  settled by B-003 and the first build]", ["B-003", "the first build"])):
            settled, bad, _ = judged(guide + step % tag)
            for n in names:
                assert not bad and " ".join(tag.split()) in [t for _, _, t in settled[n]], (tag, bad)
        # and as the job sees it: the printed check itself fails on the bare one and not on the other
        for tag, fails in (("[assumed: 3 mm; settled by B-006]", False), ("[assumed: 3 mm]", True)):
            g.write_text(guide + step % tag)
            with contextlib.redirect_stdout(io.StringIO()) as printed:
                assert check_assumed() is fails, printed.getvalue()
            assert f"(Step 99.1) {tag}" in printed.getvalue(), printed.getvalue()
        for tag, why in (("[assumed]", "does not say"), ("[Assumed: 3 mm, B-006]", "does not say"),
                         ("[derived from assumed: ICD-02\nsection 8]", "does not say"),
                         ("[assumed; settled by B-998]", "does not exist"), ("[assumed; settled by T-9999]", "does not exist"),
                         ("[assumed; settled by B-006 and B-998]", "does not exist"), ("[assumed; settled by someone]", "names no")):
            got = judged(guide + step % tag)[1]
            assert len(got) == 1 and why in got[0], (tag, got)
        # an old tag passes in its own words and place only: gone, it frees no place for a bare one; repeated or reworded, it fails
        for was in [t for t in OLD_TAGS["release/guide/ASSEMBLY.md"] if guide.count(t) == 1]:
            assert was in [t for _, t, _ in judged(guide.replace(was, ""))[2]], was
            for text in (guide.replace(was, "") + step % "[assumed; my guess]", guide + step % was, guide.replace(was, was[:-1] + ", x]")):
                assert len(judged(text)[1]) == 1, was
        g.write_text(guide + "\nA new figure, 3 mm [assumed], with S-999 and P-998.\n")
        # T-0138's gaps: any case, YAML/TOML/HTML, four-digit IDs, and a swap is caught although the count holds
        (tmp / "release" / "x.yaml").write_text("speed: 3 [Assumed]\npart: S-1234\n")
        (tmp / "release" / "x.html").write_text("<p>[ASSUMED: CI] F-0042</p>")
        assert len(assumed_values()) == base_a + 3, "a tag in another case or file type was missed"
        assert {"S-1234", "F-0042"} <= set(unknown_ids()[0]), "a four-digit ID or a YAML/HTML file was missed"
        assert set(unknown_ids()[0]) - BASELINE["unknown_ids"], "new IDs would not fail the set baseline"
        # OP-9 (T-0473): each thing the line asks for fails by name when it is taken away; met only beside a green `cad / build`
        plan, yml = (ROOT / "release" / "print" / "print-plan.md").read_text(), (ROOT / ".github" / "workflows" / "cad.yml").read_text()
        assert print_plan_problems(plan, yml) == [], print_plan_problems(plan, yml)
        row = next(x for x in plan.splitlines() if x.startswith("| P-030 |"))
        piece = next(x for x in plan.splitlines() if x.startswith("| `bin_shell` |"))
        for p, y, text in ((plan.replace(row + "\n", ""), yml, "does not name: P-030"), (plan + row + "\n", yml, "more than once: P-030"),
                           (plan.replace(piece, piece.replace("S-086", "S-999")), yml, "no filament row: bin_shell"),
                           (plan, yml.replace("name: print-set", "name: other"), "does not check the plan"),
                           (plan, yml.replace("python3 cad/print_set.py --check", "# python3 cad/print_set.py --check"), "does not check the plan")):
            assert any(text in w for w in print_plan_problems(p, y)), (text, print_plan_problems(p, y))
        guides9 = {"ASSEMBLY.md": "### Tools you must own\n| Calipers |\n## Next\n- **Tools:** calipers, a lathe\n"}
        assert unlisted_tools(guides9) == ["ASSEMBLY.md:4 lathe"], unlisted_tools(guides9)
        for runs9, want in ((None, HAND), ({}, NOT), ({"demo.yml": {"jobs": {"cad / build": "failure"}}}, NOT), ({"demo.yml": {"jobs": {"cad / build": "success"}}}, MET)):
            st9 = next(s for k, s, _ in order_point([], today=date(2026, 12, 9), pending=[], runs=runs9, bom_check=0) if k == "OP-9")
            assert st9 == want, (runs9, st9)
        # OP-8: the 30-day rule and the not-priced table are read
        op = dict((k, (st, w)) for k, st, w in order_point([], today=date(2099, 1, 1)))
        assert op["OP-8"][0] == NOT and "over 30 days" in op["OP-8"][1], op["OP-8"]
        # T-0215: XML, G-code, SVG, JavaScript and suffix-less files, and five-digit IDs
        for name, body in (("a.xml", "<p>S-0901</p>"), ("a.gcode", "; part P-0902"), ("a.svg", "<text>F-0903</text>"),
                           ("a.js", "const p = 'S-0904';"), ("Makefile", "part S-0905"), ("b.md", "S-12345")):
            (tmp / "release" / name).write_text(body)
        assert {"S-0901", "P-0902", "F-0903", "S-0904", "S-0905", "S-12345"} <= set(unknown_ids()[0]), unknown_ids()[0]
        # T-0215 OP-8: an emptied "Not priced yet" table (UNPRICED = [] and a rebuild) does not make OP-8 met by
        # itself: without the manifest it is by hand, and a manifest whose parts map to no row is not met
        bom = tmp / "release" / "bom" / "bom.csv"     # every row fresh and with a substitute, so only OP-8's mappings are left
        rows = list(csv.DictReader(bom.open()))
        with bom.open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows({**r, "date_verified": "2026-12-09", "substitute": r["substitute"] or "any"} for r in rows)
        op = dict((k, (st, w)) for k, st, w in order_point([], today=date(2026, 12, 9), pending=[], bom_check=0))
        assert op["OP-8"][0] == HAND and "NOT checked without" in op["OP-8"][1], op["OP-8"]
        asm = {"instances": [{"part": "m"}], "parts": {"m": {"kind": "bought", "model": {"bom_id": "S-77777"}}}}
        op = dict((k, (st, w)) for k, st, w in order_point([], today=date(2026, 12, 9), pending=[], asm=asm, bom_check=0))
        assert op["OP-8"][0] == NOT and "map to no row" in op["OP-8"][1], op["OP-8"]
        op = dict((k, (st, w)) for k, st, w in order_point([], today=date(2026, 12, 9), pending=[], asm={"instances": [], "parts": {}}, bom_check=0))
        assert op["OP-8"][0] == NOT and "cannot be read" in op["OP-8"][1], op["OP-8"]
        # T-0452 OP-8, ADR-0023 Amendment 1: the real file is in the form the check reads, then the three ways one by one
        assert blueprint_rows()[2] is None and blueprint_rows()[0] and blueprint_rows()[1], blueprint_rows()
        parts_list = tmp / COMPONENTS

        def op8(reason="fastener: x", asm=..., rows=("S-701", "S-702", "S-703", "S-704"), extra=(), text=None):
            """Four machine rows: S-701 drawn by cad, S-702 a component, S-703 a run, S-704 excluded for `reason`."""
            with bom.open("w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=["id", "use", "date_verified", "substitute"])
                w.writeheader()
                w.writerows({"id": i, "use": "bench" if i == "S-799" else "machine", "date_verified": "2026-12-09",
                             "substitute": "any"} for i in rows)
            parts_list.write_text(text if text is not None else json.dumps(
                {"components": [{"bom_id": "S-702"}, {"bom_id": None}], "paths": [{"bom_id": "S-703"}],
                 "excluded": [{"bom_id": "S-704", "reason": reason}, *extra]}))
            asm = {"instances": [{"part": "m"}], "parts": {"m": {"kind": "bought", "model": {"bom_id": "S-701"}}}} if asm is ... else asm
            return next((st, w) for k, st, w in order_point([], today=date(2026, 12, 9), pending=[], asm=asm, bom_check=0)
                        if k == "OP-8")
        for word in EXEMPT:
            assert op8(word + " x")[0] == MET, (word, op8(word + " x"))
        # each way alone: take it away and exactly that row is left, by name
        other = {"instances": [{"part": "m"}], "parts": {"m": {"kind": "bought", "model": {"bom_id": "S-702"}}}}
        assert op8(asm=other)[0] == NOT and "1 machine rows are neither" in op8(asm=other)[1] and "(S-701)" in op8(asm=other)[1], op8(asm=other)
        doc = {"components": [{"bom_id": "S-702"}], "paths": [{"bom_id": "S-703"}], "excluded": [{"bom_id": "S-704", "reason": "wire: x"}]}
        assert op8(text=json.dumps(doc))[0] == MET
        for key, row in (("components", "S-702"), ("paths", "S-703"), ("excluded", "S-704")):
            st, w = op8(text=json.dumps({**doc, key: [{"bom_id": "S-1"}]}))
            assert st == NOT and f"({row})" in w, (key, w)
        # every other reason leaves the row, the real ones of the amendment first; so does a second, refused reason
        for reason in ("small part: a magnet", "thin film: over the lens", "drawn by cad, not here: the reeds", "tool: a tap",
                       "a fastener: x", "fastener x", "Fastener: x", "small part: a fastener: x", "", None, ["fastener:"]):
            assert op8(reason)[0] == NOT and "(S-704)" in op8(reason)[1], (reason, op8(reason))
        assert op8(extra=({"bom_id": "S-704", "reason": "small part: x"},))[0] == NOT
        many = [f"S-{n}" for n in range(710, 722)]        # all the rows left are listed, not the first five; a bench row never is
        w = op8(rows=["S-701", *many, "S-799"])[1]
        assert ", ".join(many) in w and "12 machine rows" in w and "S-799" not in w, w
        assert op8(asm=None)[0] == HAND and "(S-701)" in op8(asm=None)[1], op8(asm=None)     # only the manifest shows that one
        # the other direction has no exemption: a bought instance whose row is excluded but not in the register, or none
        for model in ({"bom_id": "F-777"}, {}, None):
            st, w = op8(asm={"instances": [{"part": "m"}, {"part": "n"}], "parts": {
                "m": {"kind": "bought", "model": {"bom_id": "S-701"}}, "n": {"kind": "bought", "model": model}}},
                extra=({"bom_id": "F-777", "reason": "fastener: x"},))
            assert st == NOT and "1 bought parts in the manifest map to no row (n)" in w, (model, w)
        # demo/components.json missing, unreadable or in another form: not met, with the manifest or without, nothing exempt
        for text in ("", "{", "[]", "{}", json.dumps({**doc, "excluded": {}}), json.dumps({**doc, "paths": []}),
                     json.dumps({"parts": doc["components"], "paths": doc["paths"], "excluded": doc["excluded"]}),
                     json.dumps({**doc, "components": ["S-702"]})):
            st, w = op8(text=text)
            assert st == NOT and COMPONENTS in w and "S-702, S-703, S-704" in w, (text, w)
            assert op8(text=text, asm=None)[0] == NOT, text
        parts_list.unlink()
        assert blueprint_rows()[2] and "cannot be read" in blueprint_rows()[2], blueprint_rows()
        for a in (asm, None):
            op = dict((k, (st, w)) for k, st, w in order_point([], today=date(2026, 12, 9), pending=[], asm=a, bom_check=0))
            assert op["OP-8"][0] == NOT and "cannot be read" in op["OP-8"][1], op["OP-8"]
        # T-0387 OP-10: first the real file is in the form the check reads (a rename there must be made here too)
        assert missing_on_a_pi((real / HARDWARE).read_text())[1] is None, missing_on_a_pi((real / HARDWARE).read_text())
        hw = tmp / HARDWARE
        hw.parent.mkdir(parents=True, exist_ok=True)
        runs_ok = 'def build(kind):\n    if kind == "pi":\n        return _pi()\n'
        refuses = 'def build(kind):\n    if kind == "pi":\n        raise NotBuilt("no")\n'
        jobs = {"install on arm64 Debian 13": "success", "install on the Pi OS image": "success"}
        ok = {"status": "completed", "conclusion": "success", "url": "u", "jobs": jobs}
        green = {wf: ok for wf in ("fw-board.yml", "fw-pi-install.yml", "service-install.yml")}

        def op10(runs=green, source="MISSING_ON_A_PI = ()\n" + runs_ok):
            hw.write_text(source)
            return next((st, w) for k, st, w in order_point([], today=date(2026, 12, 9), pending=[], runs=runs, bom_check=0)
                        if k == "OP-10")
        # nothing missing and every run green is met, or the cases below would prove nothing; without the runs, by hand
        assert op10()[0] == MET, op10()
        assert op10(source="import nowhere_to_be_found\nMISSING_ON_A_PI: tuple = ()\n" + runs_ok)[0] == MET, "it was imported"
        assert op10(runs=None)[0] == HAND and "service-install" in op10(runs=None)[1], op10(runs=None)
        for runs in (green, None):      # a part missing: not met with or without the runs, and named
            st, w = op10(runs, 'MISSING_ON_A_PI = (\n    "the camera (x)",\n    "the inputs",\n)\n' + runs_ok)
            assert st == NOT and "2 parts missing" in w and "the camera (x)" in w and "the inputs" in w, w
        for source in ("", "MISSING = ()\n" + runs_ok, "def build(:\n", "MISSING_ON_A_PI = found()\n" + runs_ok,
                       'MISSING_ON_A_PI = ""\n' + runs_ok, 'MISSING_ON_A_PI = ("",)\n' + runs_ok, "MISSING_ON_A_PI = None\n" + runs_ok,
                       "MISSING_ON_A_PI = ()\nMISSING_ON_A_PI += (camera,)\n" + runs_ok,
                       "if True:\n    MISSING_ON_A_PI = ()\n" + runs_ok, "MISSING_ON_A_PI = ()\n", "MISSING_ON_A_PI = ()\n" + refuses):
            assert op10(source=source)[0] == NOT, source
        for wf in ("fw-pi-install.yml", "service-install.yml"):
            for what, r in (("did not run", None), ("failure", {**ok, "conclusion": "failure"}),
                            ("in_progress", {**ok, "status": "in_progress", "conclusion": None}),
                            ("no job on the Pi OS image", {**ok, "jobs": {"install on arm64 Debian 13": "success"}}),
                            ("no job on the Pi OS image", {k: v for k, v in ok.items() if k != "jobs"}),
                            ("not green", {**ok, "jobs": {**jobs, "install on the Pi OS image": "skipped"}})):
                st, w = op10({**green, wf: r})
                assert st == NOT and wf in w and what in w, (wf, what, w)
        assert op10({**green, "fw-board.yml": None})[0] == NOT
        hw.unlink()
        op = dict((k, (st, w)) for k, st, w in order_point([], today=date(2026, 12, 9), pending=[], runs=green, bom_check=0))
        assert op["OP-10"][0] == NOT and "cannot be read" in op["OP-10"][1], op["OP-10"]
        script = tmp / "release" / "software" / "install.sh"
        script.rename(script.with_name("install-old.sh"))
        assert op10()[0] == NOT and "release/software/install.sh missing" in op10()[1], op10()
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
        # T-0161: the samples_tolerance tie holds now and fails when the firmware drifts from TH-H1
        assert all(ok for *_, ok in ties()), ties()
        c = tmp / "simulation" / "klipper" / "config" / "machine.cfg"
        c.write_text(re.sub(r"(?m)^samples_tolerance:.*$", "samples_tolerance: 0.05", c.read_text()))
        assert not any(ok for *_, ok in ties()), "a samples_tolerance unlike TH-H1 was not caught"
        # T-0227: pocket ids by column. Each planted line must be caught, by the rule named; the clean ones never
        assert pocket_ids() == [], pocket_ids()
        planted = {
            "The card is held at the station over pocket 19.": "station",
            "Lay the card on the `photo_station_frame`, the same opening as the machine's pocket 20.": "station",
            "Feed tray 28 is pulled out first.": "tray",
            "The retrieved and reject trays 29 and 30.": "tray",
            "Scratch pockets 20 and 21 hold the dig.": "scratch",
            "The camera bay 2 has no floor.": "bay",
            "A four-column wall has pocket ids 1 to 49.": "pocket",
            "Touch the land beside pocket 60.": "pocket",
            "Over 7 (19 along the wall).": "old numbering",
        }
        clean = ("Shut the tray 30 times with 50 cards on it.", "Pocket 3 drops flat; pocket 65.3 mm wide.",
                 "Trays 10, 11 and 12 by pocket column; the station over pocket 7, bay 1.",
                 "Scratch pockets 2 and 8.", "Ids 1 to 48 are pocket ids.",
                 "Tray 10 seated; tray 12 at 0.5 mm.")
        doc = tmp / "human" / "bench" / "B-999-ids.md"
        for line, rule in planted.items():
            doc.write_text(line + "\n")
            assert [r for _, r, *_ in pocket_ids()] == [rule], (line, pocket_ids())
        doc.write_text("\n".join(clean) + "\n")
        assert pocket_ids() == [], pocket_ids()
        # the roles follow the firmware: a station moved in machine.cfg makes every document naming the old one wrong
        c.write_text(re.sub(r"(?m)^variable_station_pocket:.*$", "variable_station_pocket: 4", c.read_text()))
        moved = pocket_ids()
        assert {(r, tuple(i)) for _, r, i, _ in moved} == {("station", (7,))}, moved
        assert any(w.startswith("human/bench/B-999-ids.md") for w, *_ in moved), moved
        self_test_marks(tmp)
    finally:
        ROOT = real
        shutil.rmtree(tmp)
    print("self-test ok")
    return 0


if __name__ == "__main__":
    sys.exit(self_test() if "--test" in sys.argv else main())
