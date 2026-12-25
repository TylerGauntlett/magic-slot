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
  4. ADR-0023's order-point lines OP-8 to OP-11: met, not met with the reason, or by hand (`meta/order_point.py`
     prints all fourteen on this, T-0138).
  5. Ties between a threshold and the firmware (T-0161): `[probe] samples_tolerance` in
     `simulation/klipper/config/machine.cfg` equals TH-H1 in `lanes/qa/thresholds.md`.
  6. Pocket ids in the live documents (T-0227): the ICDs, the interfaces README, the bench pages, `thresholds.md` and
     the Markdown under `release/` name pockets by column (ICD-01 section 2). A pocket id past the largest wall a
     starter serves, a station, bay or tray named by an id that is not the firmware's (`machine.cfg`), or a scratch
     pocket that is neither decided (ICD-01 section 3) nor in its data file (`ICD-01-wall.json`) fails. ADRs,
     findings and run logs are history and are not read (ADR-0021). Check 6 has no baseline: nothing on `main` fails it.

Check 1 fails only when the count rises above BASELINE: lowering it is progress, so lower the baseline in the same
pull request. Check 2 fails on any unknown ID that is not in BASELINE's set, so one unknown ID cannot be swapped for
another (T-0138); remove an ID from the set when its row lands. Check 3 fails on any new violation. Check 4 never
fails: the release is honestly unfinished. Check 5 fails whenever a tie does not hold.

Matching (T-0138, T-0215): evidence tags in any case (`[Assumed]` counts); part IDs of three to five digits
(`S-12345`); the text files read are those in TEXT_SUFFIXES, which include YAML, TOML, HTML, XML, G-code, SVG,
JavaScript and files with no suffix. Not read: binary print files (`.3mf`, `.stl`, `.step`) and images.

Run: python3 lanes/qa/release_checks.py          (exit 1 when a check fails)
     python3 lanes/qa/release_checks.py --test   (self-test on scratch copies)
"""
import ast
import csv
import json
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
# T-0138: unknown IDs are a set, not a count. T-0204 retired the last one (S-019, B-002 no longer names it).
BASELINE = {"assumed": 16, "unknown_ids": set()}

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

ASSUMED = re.compile(r"\[[^\]\n]*\bassumed\b[^\]\n]*\]", re.I)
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

    # OP-9: the print plan names every P- ID once; release/print/ holds print files.
    plan = ROOT / "release" / "print" / "print-plan.md"
    if not plan.exists():
        out.append(("OP-9", NOT, "no release/print/print-plan.md and no print set in release/print/"))
    else:
        ids = P_ROW.findall(plan.read_text())
        dup = sorted({i for i in ids if ids.count(i) > 1})
        files = [p for p in (ROOT / "release" / "print").rglob("*") if p.suffix.lower() in (".3mf", ".stl", ".step")]
        why = ([f"P- IDs named more than once: {', '.join(dup)}"] if dup else []) + \
              ([] if files else ["no print files in release/print/ (cad builds them as an artifact only)"])
        out.append(("OP-9", NOT, "; ".join(why)) if why else
                   ("OP-9", HAND, f"plan names {len(ids)} P- IDs once each; check filament per part and the tools "
                                  "the guides use are listed"))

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
DECIDED_SCRATCH = {2, 8}   # one scratch pocket a level, by column [derived: ICD-01 section 3, T-0094]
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
            "scratch": DECIDED_SCRATCH | drawn_scratch,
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

    print("\nresult: " + ("FAIL" if failed else "ok"))
    return 1 if failed else 0


def self_test():
    """The checks must catch what they claim to: a new assumed tag, a new unknown ID, a task with no finding."""
    global ROOT
    import shutil
    import tempfile
    real = ROOT
    tmp = Path(tempfile.mkdtemp())
    for d in ("release", "human/bench", "docs/decisions", "tasks", "lanes", "sync/runs", "meta", "human",
              "simulation/klipper/config", "docs/interfaces"):
        if (real / d).exists() and not (tmp / d).exists():
            shutil.copytree(real / d, tmp / d)
    (tmp / "demo").mkdir()
    shutil.copy(real / COMPONENTS, tmp / COMPONENTS)
    ROOT = tmp
    try:
        base_a, base_u = len(assumed_values()), len(unknown_ids()[0])
        g = tmp / "release" / "guide" / "ASSEMBLY.md"
        g.write_text(g.read_text() + "\nA new figure, 3 mm [assumed], with S-999 and P-998.\n")
        assert len(assumed_values()) == base_a + 1, "a new [assumed] was not counted"
        assert set(unknown_ids()[0]) >= {"S-999", "P-998"}, "a new unknown ID was not found"
        assert len(unknown_ids()[0]) == base_u + 2
        # T-0138's gaps: any case, YAML/TOML/HTML, four-digit IDs, and a swap is caught although the count holds
        (tmp / "release" / "x.yaml").write_text("speed: 3 [Assumed]\npart: S-1234\n")
        (tmp / "release" / "x.html").write_text("<p>[ASSUMED: CI] F-0042</p>")
        assert len(assumed_values()) == base_a + 3, "a tag in another case or file type was missed"
        assert {"S-1234", "F-0042"} <= set(unknown_ids()[0]), "a four-digit ID or a YAML/HTML file was missed"
        assert set(unknown_ids()[0]) - BASELINE["unknown_ids"], "new IDs would not fail the set baseline"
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
        hw.parent.mkdir(parents=True)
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
                 "Scratch pockets 2 and 8; the twin uses 8 and 9.", "Ids 1 to 48 are pocket ids.",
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
    finally:
        ROOT = real
        shutil.rmtree(tmp)
    print("self-test ok")
    return 0


if __name__ == "__main__":
    sys.exit(self_test() if "--test" in sys.argv else main())
