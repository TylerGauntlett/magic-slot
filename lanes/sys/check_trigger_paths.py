#!/usr/bin/env python3
"""Every path-filtered workflow must start when a file its checks read changes (T-0199).

A workflow with a `paths:` filter runs only when a changed file matches it. If a test reads a document the filter
leaves out (say `simulation/twin/test_icd.py` reads ICD-01 and the filter lists only `simulation/twin/**`), a pull
request that edits that document shows green without the test having run. This script finds those reads from the
code and fails on any that the filter does not cover.

    python3 lanes/sys/check_trigger_paths.py              # check every workflow; exit 1 on a gap
    python3 lanes/sys/check_trigger_paths.py --list       # also print, per workflow, every file it was found to read
    python3 lanes/sys/check_trigger_paths.py --self-test  # drop a path from a filter in memory and require a gap

It also fails when a workflow that pull requests start is not in the table "Checks that must be green" of
meta/PROTOCOL.md (T-0250): the reviewer merges on that table, so a workflow it leaves out can be red unseen.

How a read is found (static; nothing is run):

* Entry points are the tokens of each job's `run:` text that name a tracked file or folder (`pytest simulation/twin`,
  `python3 lanes/bom/build_bom.py`, `python3 -m pkg.module`), read from the folder the line stands in:
  `working-directory:` (step, job or workflow) and every `cd` before it in the same block. A folder means the
  `test_*.py`, `*_test.py` and `conftest.py` files under it (what pytest collects); a bare `pytest` means the folder
  it stands in. Jobs whose `if:` names only other events are skipped. A shell script called only with arguments is
  read up to `[ "$#" -eq 0 ] || exit 0`.
* From each Python file: its imports (and `importorskip`, `import_module("x")`), plain, dotted (`from
  simulation.twin import params`) and relative (`from . import d2f`), resolved against its own folder, every folder
  any visited file puts on `sys.path`, and the root; and every path it spells out in string constants, whole
  (`"docs/interfaces/ICD-04-service-api.md"`) or in pieces (`ROOT / "docs" / "decisions"`, `os.path.join(ROOT,
  "docs", ...)`), also through a name the file assigns once (`PARTS = ROOT / "cad" / "parts"`, `NAME = "x.json"`). A `.glob()` on such a
  path means the files it matches (an f-string's `{...}` as `*`), `.iterdir()`, `os.listdir`, `os.scandir` and
  `os.walk` the files in the folder. Docstrings and strings with spaces are ignored.
* From each shell script: tokens that name a tracked file, relative to where it stands, the repository or the
  script's folder (`$HERE/refuse.gcode`). From a Klipper config: its `[include ...]` lines.
* `paths-ignore` is read as "every path but those".

What it CANNOT see (a green check says nothing about these; whoever writes one adds the path to the filter by hand):

* a file name only known when the code runs: an argument, a loop variable (but for a tuple of constants), a name bound
  twice, a folder held in another module (`T.DATA / "x.json"`: which folder?), a name read from a file;
* an f-string outside a glob: `ROOT / "lanes" / "elec" / "scripts" / f"{name}.py"` loads a module nobody names. The four
  such lines there are were read by hand in T-0250 (its finding lists them), and one was a real gap;
* code inside a string: `python3 -c "..."` and here-documents. Its imports are never followed; a path in a
  here-document is found as a shell token, one inside `-c "..."` is not when the quoted text holds a space;
* what is in the subfolders `.iterdir()` lists, unless the code spells the path;
* files a program outside the repository opens for itself: `docker build` contexts and `COPY`, `pip install -r`'s
  nested files, `unittest discover`, `make`, `node` and its imports, a `uses: ./...` action or called workflow;
* `pull_request_target` and `workflow_run` triggers, and a `branches:` filter on `pull_request`;
* a `git diff -- <paths>` scope inside a step (demo.yml's before/after comment has one).

It errs the other way too: a path a file names but never opens is reported. Those are in ALLOWED below, each with its
reason. The finding of T-0199 has the audit this was checked against (every path-filtered workflow traced with strace).
"""
from __future__ import annotations

import ast
import copy
import functools
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import yaml
except ImportError:  # board.yml installs it; say so rather than fail obscurely
    sys.exit("check_trigger_paths.py needs PyYAML: pip install pyyaml")

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"
PROTOCOL = ROOT / "meta" / "PROTOCOL.md"

# (workflow, glob of the file read) -> why the filter leaves it out. Keep this short: every line is a way for a
# check to stay green without running.
ALLOWED = {
    ("solidcraft.yml", "cad/**"):
        "a probe of a CAD tool (T-0183): it exports two parts to try the tool on and checks nothing of cad's; cad's own "
        "workflow checks the parts. Re-running a 10-minute probe on every part change would test nothing new",
    ("cad.yml", "docs/decisions/ADR-0016-bin-module-mechanics.md"):
        "cad/assembly.py writes this path into the manifest as a source label (`src = ...`); it never opens it",
    ("cad.yml", "docs/interfaces/ICD-02-electrical.md"):
        "cad/tests/test_base_fit.py calls only cable_runs.py's cut_lengths(), which does not open it (T-0456, traced); `elec cables` holds the two together",
    ("cad.yml", "demo/cad_positions.json"):
        "the same call: cut_lengths() does not open it (T-0456, traced)",
    **{("cad.yml", f): "cad/print_set.py takes build_bom.py's lists, PRINT_FILL and rows(), which open none of the pages its checks and "
                       "its order page read (T-0473, traced); `bom` holds those"
       for f in ("human/bench/B-001-recognition-bench.md", "human/bench/B-002-pick-rig.md", "human/bench/B-003-tolerance-coupon.md",
                 "human/bench/B-004-measure-cards.md", "human/bench/B-005-shelf-joint.md", "human/bench/B-006-base-joint.md", "human/bench/B-007-first-build.md",
                 "human/orders/order-03-one-order.md", "release/guide/ASSEMBLY.md")},
    ("fw-board.yml", "simulation/klipper/facts.sh"):
        "run.sh calls it only after a failure, to print Klipper's facts; `|| true`, so it cannot change the result",
    ("sim-e2e.yml", "simulation/klipper/facts.sh"):
        "run.sh calls it only after a failure, to print Klipper's facts; `|| true`, so it cannot change the result",
}

# Files no workflow's result depends on, whoever names them.
IGNORED = ("README.md",)


def tracked() -> set[str]:
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True).stdout
    return set(out.split())


FILES = tracked()
DIRS = {str(Path(f).parent) for f in FILES} | {str(p) for f in FILES for p in Path(f).parents if str(p) != "."}


def glob_rx(pattern: str) -> re.Pattern:
    """GitHub's `paths` syntax: `**` crosses folders, `*` does not; `**/x` is also x itself, with no folder before it."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out += "(?:.*/)?"
            i += 3
        elif pattern.startswith("**", i):
            out += ".*"
            i += 2
        elif pattern[i] == "*":
            out += "[^/]*"
            i += 1
        elif pattern[i] == "?":
            out += "[^/]"
            i += 1
        else:
            out += re.escape(pattern[i])
            i += 1
    return re.compile(out + r"\Z")


def matches(path: str, patterns: list[str]) -> bool:
    hit = False
    for p in patterns:                       # a later `!pattern` excludes again, as GitHub reads it
        if p.startswith("!"):
            if glob_rx(p[1:]).match(path):
                hit = False
        elif glob_rx(p).match(path):
            hit = True
    return hit


def norm(p: str) -> str | None:
    """A repository-relative path, or None if it leaves the repository."""
    parts: list[str] = []
    for seg in p.replace("\\", "/").split("/"):
        if seg in ("", "."):
            continue
        if seg == "..":
            if not parts:
                return None
            parts.pop()
        else:
            parts.append(seg)
    return "/".join(parts)


def expand(rel: str) -> set[str]:
    """Tracked files named by a path, which may be a glob or a folder (a folder gives nothing: listing is not reading)."""
    if rel is None:
        return set()
    if rel.startswith("*"):                  # no folder is known: it could be any file, so it names none
        return set()
    if any(c in rel for c in "*?["):
        rx = glob_rx(rel.replace("**/", "**"))
        return {f for f in FILES if rx.match(f)}
    return {rel} if rel in FILES else set()


# ---------------------------------------------------------------- Python

UNKNOWN = "{}"                               # a piece that _resolve() finds nothing for
NAMES: dict[str, list[str]] = {}             # the file being read: a name assigned once, to a path -> its pieces


def _chain(node: ast.AST) -> list[str] | None:
    """The string pieces of `A / "b" / "c"`, `os.path.join(A, "b", "c")` or `A.joinpath("b")`; None if not a path.
    A name that the file assigns once, to such a path, stands for its pieces. An f-string is no path here (what fills
    it is not known), only a pattern: see _pattern()."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, ast.JoinedStr):
        return [UNKNOWN]
    if isinstance(node, ast.Name) and node.id in NAMES:
        return list(NAMES[node.id])
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        left = _chain(node.left)
        right = _chain(node.right)
        return (left or []) + (right or []) if (left is not None or right is not None) else None
    if isinstance(node, ast.Call):
        f = node.func
        name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
        if name in ("join", "joinpath"):
            pieces = [] if name == "join" else (_chain(f.value) or [])
            for a in node.args:
                pieces += _chain(a) or []
            return pieces
        if name in ("Path", "PurePath", "str"):
            pieces = []
            for a in node.args:
                pieces += _chain(a) or []
            return pieces
    if isinstance(node, (ast.Name, ast.Attribute, ast.Subscript, ast.Call)):
        return []                            # ROOT, HERE, Path(__file__).parents[2]: a base, not a piece
    return None


def _bases(module: str) -> list[str]:
    """Where a path written in `module` may start: the repository root, the module's folder and its parents."""
    here = Path(module).parent
    return [""] + [str(p) for p in [here, *here.parents] if str(p) != "."]


def _resolve(pieces: list[str], module: str) -> set[str]:
    """Tracked files (or folders, returned with a trailing /) that `pieces` name from some base of `module`."""
    rel = "/".join(p.strip("/") for p in pieces if p.strip("/"))
    if not rel or " " in rel or "\n" in rel or "{" in rel:
        return set()
    found: set[str] = set()
    for base in _bases(module):
        cand = norm(f"{base}/{rel}" if base else rel)
        if cand is None:
            continue
        hit = expand(cand)
        if hit:
            found |= hit
            break                            # the nearest base that names something is the one meant
        if cand in DIRS:
            found.add(cand + "/")
            break
    return found


def _pattern(node: ast.AST) -> str | None:
    """A glob's pattern; in an f-string each `{...}` may be anything, so `f"{bench}-*.md"` is `*-*.md`."""
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "*" for v in node.values)
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def _learn_names(tree: ast.AST) -> None:
    """Fill NAMES from `PARTS = ROOT / "cad" / "parts"`: names bound exactly once in the file, by a plain assignment.
    A name bound twice (or also an argument, a loop variable) could be either, so it stays unknown."""
    NAMES.clear()
    bound: dict[str, int] = {}
    for n in ast.walk(tree):
        name = n.id if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load) else n.arg if isinstance(n, ast.arg) else None
        if name:
            bound[name] = bound.get(name, 0) + 1
    plain = [n for n in ast.walk(tree) if isinstance(n, ast.Assign) and len(n.targets) == 1
             and isinstance(n.targets[0], ast.Name) and bound[n.targets[0].id] == 1]
    for n in sorted(plain, key=lambda n: n.lineno):       # in order, so B = A / "x" finds A
        if isinstance(n.value, (ast.BinOp, ast.Call, ast.Constant)):
            pieces = _chain(n.value)
            if pieces:
                NAMES[n.targets[0].id] = pieces


def _imported(node: ast.Import | ast.ImportFrom, module: str) -> tuple[set[str], set[str]]:
    """(dotted names to find on sys.path, files a relative import names). `from a.b import c` may mean the module
    a/b.py or a/b/c.py, so both names are given; the one that is no file is dropped later."""
    if isinstance(node, ast.Import):
        return {a.name for a in node.names}, set()
    names = [node.module] if node.module else []
    names += [f"{node.module}.{a.name}" if node.module else a.name for a in node.names if a.name != "*"]
    if not node.level:
        return set(names), set()
    package = Path(module).parent
    for _ in range(node.level - 1):
        package = package.parent
    here = "" if str(package) == "." else str(package)
    return set(), {f for n in names for f in module_files(n, [here])} | ({f"{here}/__init__.py".lstrip("/")} & FILES)


def module_files(name: str, dirs: list[str]) -> list[str]:
    """The tracked files that importing the dotted `name` runs, from the first of `dirs` that holds it: the module
    and the `__init__.py` of every package above it. Empty when no folder holds it (the standard library, a package)."""
    parts = name.split(".")
    for d in dirs:
        at = [norm(f"{d}/{'/'.join(parts[:i])}") for i in range(1, len(parts) + 1)]
        hit = [f for f in (f"{at[-1]}.py", f"{at[-1]}/__init__.py") if f in FILES]
        if hit:
            return hit[:1] + [f"{a}/__init__.py" for a in at[:-1] if f"{a}/__init__.py" in FILES]
    return []


def _docstrings(tree: ast.AST) -> set[int]:
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                ids.add(id(first.value))
    return ids


LISTS_FOLDER = {"iterdir": "*", "listdir": "*", "scandir": "*", "walk": "**"}   # what each one can hand to open()
RUNS_FILE = ("spec_from_file_location", "run_path", "SourceFileLoader", "exec_module")


@functools.lru_cache(maxsize=None)
def python_reads(module: str) -> tuple[set[str], set[str], set[str], set[str], bool, set[str]]:
    """(files named, Python files run by path, folders named, modules imported, needs build123d, files only listed by
    a glob or a folder listing) of one file."""
    try:
        tree = ast.parse((ROOT / module).read_text(errors="replace"), module)
    except SyntaxError:
        return set(), set(), set(), set(), False, set()
    skip = _docstrings(tree)
    _learn_names(tree)
    data: set[str] = set()
    code: set[str] = set()
    dirs: set[str] = set()
    imports: set[str] = set()
    inside: set[int] = set()                 # constants already read as part of a longer path expression
    globbed: set[str] = set()                # files a glob lists: read (or listed), never run
    cad = any(isinstance(n, (ast.Import, ast.ImportFrom)) and "build123d" in ast.dump(n) for n in tree.body)

    def take(found: set[str], run: bool = False):
        for f in found:
            if f.endswith("/"):
                dirs.add(f[:-1])
            else:
                (code if run and f.endswith(".py") else data).add(f)

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names, files = _imported(node, module)
            imports |= names
            code |= files
        elif isinstance(node, ast.Call):
            f = node.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
            if name in ("import_module", "importorskip") and node.args and isinstance(node.args[0], ast.Constant):
                imports.add(str(node.args[0].value))
            elif name in RUNS_FILE:
                for a in node.args:
                    pieces = _chain(a)
                    if pieces:
                        take(_resolve(pieces, module), run=True)
                        inside |= {id(n) for n in ast.walk(a)}
            elif name in LISTS_FOLDER and isinstance(f, ast.Attribute):
                folder = f.value if name == "iterdir" else node.args[0] if node.args else None
                base = _chain(folder) if folder is not None else None
                if base:                     # the files in the folder; `walk` goes down
                    globbed |= {g for g in _resolve(base + [LISTS_FOLDER[name]], module) if not g.endswith("/")}
            elif name in ("glob", "rglob") and isinstance(f, ast.Attribute) and node.args \
                    and _pattern(node.args[0]):
                base = _chain(f.value)
                if base:                     # a glob on a path we cannot read (an argument) names nothing we know
                    pat = _pattern(node.args[0])
                    pat = pat if name == "glob" else "**/" + pat
                    globbed |= {g for g in _resolve(base + [pat], module) if not g.endswith("/")}
                    inside |= {id(n) for n in ast.walk(f.value)} | {id(node.args[0])}
        if isinstance(node, (ast.BinOp, ast.Call)) and id(node) not in inside:
            pieces = _chain(node)
            if pieces and len(pieces) > 1 or (pieces and isinstance(node, ast.BinOp)):
                take(_resolve(pieces, module))
                inside |= {id(n) for n in ast.walk(node)}
    # `[ROOT / "simulation" / "klipper" / f for f in ("refuse.gcode", "test_macros.py")]`: each name in the tuple.
    for node in ast.walk(tree):
        gens = node.generators if isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)) \
            else [node] if isinstance(node, ast.For) else []
        for g in gens:
            if isinstance(g.target, ast.Name) and isinstance(g.iter, (ast.Tuple, ast.List)) and g.iter.elts and \
                    all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in g.iter.elts):
                for sub in ast.walk(node):
                    if isinstance(sub, ast.BinOp) and isinstance(sub.op, ast.Div) and \
                            isinstance(sub.right, ast.Name) and sub.right.id == g.target.id:
                        base = _chain(sub.left)
                        if base:
                            for e in g.iter.elts:
                                globbed |= {f for f in _resolve(base + [e.value], module) if not f.endswith("/")}
                        inside |= {id(n) for n in ast.walk(sub)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip \
                and id(node) not in inside and "/" in node.value:
            take(_resolve([node.value], module))
    return data, code, dirs, imports, cad, globbed


# ---------------------------------------------------------------- shell, config

TOKEN = re.compile(r"[A-Za-z0-9_.$/{}*-]+")
QUOTED = re.compile(r'"[^"\n]*"|\'[^\'\n]*\'')
ARGS_STOP = re.compile(r'\[\s*"\$#"\s*-eq\s*0\s*\]\s*\|\|\s*exit\s+0')   # run.sh: "with arguments, stop here"


def _unmessage(line: str) -> str:
    """The line without comments and without quoted text that has a space in it (a message, not a path)."""
    if line.lstrip().startswith("#"):
        return ""
    line = QUOTED.sub(lambda m: " " if " " in m.group(0) else m.group(0)[1:-1], line)
    return re.sub(r"(^|\s)#.*$", "", line)


CD = re.compile(r"""(?<![\w-])cd\s+(?:--\s+)?("[^"\n]*"|'[^'\n]*'|[^\s;&|)]+)""")
HEREDOC = re.compile(r"<<-?\s*([\"']?)(\w+)\1")
PYTEST = re.compile(r"(?:^|[;&|(]|\bpython3?\s+-m|\bcoverage\s+run\s+-m)\s*pytest\b([^;&|]*)")
RUNS_MODULE = re.compile(r"\bpython3?\s+(?:-[A-Zabd-lo-z]\S*\s+)*-m\s+([A-Za-z_][\w.]*)")


def _step_into(cwd: str, target: str) -> str:
    """The folder `cd target` leads to from `cwd`, both relative to the repository. A folder that is no part of the
    repository (`$RUNNER_TEMP/x`, one the job makes) is kept as its name when it can be, so that `cd ..` returns."""
    target = target.strip("\"'")
    whole = re.sub(r"^\$\{?(ROOT|REPO|GITHUB_WORKSPACE)\}?(/|$)", "", target)
    if whole != target:
        return norm(whole) or ""
    if "$" in target or target.startswith(("/", "~", "-")):
        return ""                            # not a folder we know: tokens are then read from the root, as before
    return norm(f"{cwd}/{target}") or ""


def shell_lines(text: str, cwd: str = ""):
    """(line, the folders it may stand in, nearest first) for each line of a shell text. A `cd` lasts to the end of
    the text, one inside `( ... )` to the end of its line; the body of a here-document changes no folder."""
    text = re.sub(r"\\\n\s*", " ", text)
    ends = ""
    for raw in text.splitlines():
        if ends:
            ends = "" if raw.strip() == ends else ends
            yield raw, [cwd]
            continue
        line = _unmessage(raw)
        stand, before = [cwd], cwd
        for m in CD.finditer(raw if line.strip() else ""):
            cwd = _step_into(cwd, m.group(1))
            stand.insert(0, cwd)
            opened = raw[:m.start()]
            if opened.count("(") > opened.count(")"):
                cwd = before
        doc = HEREDOC.search(raw)
        if doc and "<<<" not in raw:
            ends = doc.group(2)
        yield CD.sub(" ", line), stand       # a folder to stand in is not one to run


def shell_reads(text: str, here: str, cwd: str = "", with_args: bool = False) -> tuple[set[str], set[str]]:
    """(tracked files and folders, with a trailing /, that a shell script or a `run:` block names; the scripts among
    them that it calls at least once with no arguments). A folder counts only where pytest may collect it (`pytest
    simulation/twin`, parity.sh's `for suite in ...`). `with_args`: the script is only ever called with arguments, so
    what it does after `[ "$#" -eq 0 ] || exit 0` never runs."""
    if with_args and ARGS_STOP.search(text):
        text = text[:ARGS_STOP.search(text).start()]
    collects = "pytest" in text
    out: set[str] = set()
    bare: set[str] = set()

    def named(tok: str, stand: list[str]) -> set[str]:
        tok = re.sub(r"^\$\{?(HERE|ROOT|REPO|GITHUB_WORKSPACE)\}?/", lambda m: "@here/" if m.group(1) == "HERE" else "@root/", tok)
        if "$" in tok:
            return set()
        tok = tok.rstrip(".") or tok
        if tok.startswith("@here/"):
            groups = [[f"{here}/{tok[6:]}"]]
        elif tok.startswith("@root/"):
            groups = [[tok[6:]]]
        else:                                # where it stands; else the root; else beside the script
            groups = [[f"{c}/{tok}" for c in stand if c], [tok]] + ([[f"{here}/{tok}"]] if here else [])
        for group in groups:
            cands = {norm(c) for c in group}
            hit = {c if c in FILES else c + "/" for c in cands if c and (c in FILES or (c in DIRS and collects))}
            if hit:
                return hit
        return set()

    for line, stand in shell_lines(text, cwd):
        for tok in TOKEN.findall(line):
            out |= named(tok, stand)
        for m in re.finditer(r"([A-Za-z0-9_./${}-]+\.sh)\b(.*)", line):
            if not re.split(r"[;|&]", m.group(2), maxsplit=1)[0].strip():
                bare |= named(m.group(1), stand)
        for m in RUNS_MODULE.finditer(line):
            out |= set(module_files(m.group(1), stand + [""])) or set(module_files(m.group(1) + ".__main__", stand + [""]))
        for m in PYTEST.finditer(line):      # `cd software/service && pytest -q` collects the folder it stands in
            if not any(named(t, stand) for t in TOKEN.findall(m.group(1))) and "$" not in m.group(1):
                out.add((stand[0] or ".") + "/")
    return out, bare


def config_reads(path: str) -> set[str]:
    here = str(Path(path).parent)
    out = set()
    for m in re.finditer(r"^\[include\s+([^\]]+)\]", (ROOT / path).read_text(errors="replace"), re.M):
        out |= expand(norm(f"{here}/{m.group(1).strip()}") or "")
    return out


# ---------------------------------------------------------------- one workflow

def _job_runs_on_pull_request(job: dict) -> bool:
    cond = str(job.get("if", ""))
    if not cond or "pull_request" in cond:
        return True
    return not re.search(r"event_name\s*==\s*'(workflow_dispatch|schedule|push)'", cond)


def _run_blocks(wf: dict) -> list[tuple[str, str]]:
    """(text, the folder it starts in) of each `run:` step of the jobs that run on a pull request."""
    def folder(level: dict) -> str | None:
        return ((level.get("defaults") or {}).get("run") or {}).get("working-directory")
    return [(step["run"], _step_into("", str(step.get("working-directory") or folder(job) or folder(wf) or "")))
            for job in (wf.get("jobs") or {}).values() if _job_runs_on_pull_request(job)
            for step in job.get("steps") or [] if step.get("run")]


def entry_points(wf: dict) -> tuple[set[str], set[str]]:
    """(what the `run:` blocks name, the shell scripts among it that are called only with arguments)."""
    found: set[str] = set()
    bare: set[str] = set()
    for text, cwd in _run_blocks(wf):
        names, called_bare = shell_reads(text, "", cwd)
        found |= names
        bare |= called_bare
    return found, {f for f in found if f.endswith(".sh")} - bare


def installs_cad(wf: dict) -> bool:
    return bool(re.search(r"cad/requirements\.txt|build123d", "\n".join(text for text, _ in _run_blocks(wf))))


WHY: dict[str, str] = {}                     # file -> the file that led to it (for --list)


def reads(wf: dict) -> set[str]:
    """Every tracked file the workflow's pull-request jobs were found to read."""
    WHY.clear()
    entries, with_args = entry_points(wf)
    cad = installs_cad(wf)
    todo = [(t, True) for t in sorted(entries)]          # (path, followed as code)
    for t in entries:
        WHY.setdefault(t, "run:")
    seen: set[str] = set()
    followed: set[str] = set()
    syspath: set[str] = set()
    pending_imports: list[tuple[str, str]] = []

    def add(found, parent, as_code):
        for f in sorted(found):
            WHY.setdefault(f, parent)
            todo.append((f, as_code))

    while todo or pending_imports:
        while todo:
            item, as_code = todo.pop()
            seen.add(item)
            if not as_code or item in followed:
                continue
            followed.add(item)
            if item.endswith("/"):           # a folder handed to pytest or python: what it collects
                syspath.add(item[:-1])
                add([f for f in FILES if (item == "./" or f.startswith(item)) and re.search(r"(^|/)(test_[^/]*|[^/]*_test|conftest)\.py$", f)],
                    item, True)                      # what pytest collects; the rest is reached by import
                continue
            here = str(Path(item).parent)
            if item.endswith(".py"):
                data, code, dirs, imports, needs_cad, listed = python_reads(item)
                if needs_cad and not cad:    # `import build123d` fails here: nothing past it runs
                    continue
                syspath |= dirs | {here}
                # A `.py` file a module names is followed as code: it is usually run (`runpy.run_path(LAYOUT)`),
                # and the build123d rule above stops the ones that are only read for their numbers.
                add({f for f in data if not f.endswith(".py")} | (listed - data - code), item, False)
                add(code | {f for f in data if f.endswith(".py")}, item, True)
                pending_imports += [(item, name) for name in imports]
            elif item.endswith(".sh"):
                add(shell_reads((ROOT / item).read_text(errors="replace"), here, with_args=item in with_args)[0],
                    item, True)
            elif item.endswith(".cfg"):
                add(config_reads(item), item, True)
        # Imports last, so that every folder put on sys.path by a visited file counts (conftest.py and the like).
        still = []
        for importer, name in pending_imports:
            here = str(Path(importer).parent)
            # The root last: `python -m pytest` puts the folder it starts in on sys.path (`simulation.twin.params`).
            hits = module_files(name, [here, *sorted(syspath), ""])
            if hits:
                add([h for h in hits if h not in followed], importer, True)
            else:
                still.append((importer, name))   # stdlib, a package, or a folder not seen yet
        if not todo:
            break
        pending_imports = still
    return {f for f in seen if not f.endswith("/") and Path(f).name not in IGNORED}


def events(wf: dict) -> dict:
    """The workflow's `on:` as a dict, however it is spelt (`on: push`, `on: [push, pull_request]`)."""
    on = wf.get(True, wf.get("on")) or {}    # YAML 1.1 reads the key `on` as true
    return {on: None} if isinstance(on, str) else dict.fromkeys(on) if isinstance(on, list) else on


def _paths(event) -> list[str] | None:
    """An event's filter as a `paths` list, None when it has none. `paths-ignore` skips a run only when every
    changed file matches it: the same as every path but those."""
    event = event if isinstance(event, dict) else {}
    if event.get("paths-ignore") is not None:
        return (event.get("paths") or ["**"]) + [f"!{p}" for p in event["paths-ignore"]]
    return event.get("paths")


def filters(wf: dict) -> tuple[list[str] | None | bool, list[str] | None]:
    """(the pull_request filter, or None without one, or False when pull requests do not start it; push's filter)."""
    on = events(wf)
    return _paths(on["pull_request"]) if "pull_request" in on else False, _paths(on.get("push"))


def allowed(name: str, path: str) -> bool:
    return any(w == name and glob_rx(g).match(path) for (w, g) in ALLOWED)


def check(workflows: dict[str, dict], show: bool = False) -> list[str]:
    problems = []
    for name, wf in sorted(workflows.items()):
        pr_paths, push_paths = filters(wf)
        if pr_paths is False:
            if show:
                print(f"{name}: not run on pull requests")
            continue
        if pr_paths is None:
            if show:
                print(f"{name}: every pull request (no paths filter)")
            continue
        if push_paths is not None and sorted(push_paths) != sorted(pr_paths):
            problems.append(f"{name}: the push filter differs from the pull_request filter")
        odd = sorted({p for p in pr_paths if re.search(r"[?+\[]", p)})
        if odd:                              # GitHub gives these other meanings than glob_rx() does
            problems.append(f"{name}: this check cannot read the pattern(s) {', '.join(odd)}; use only * and **")
        files = reads(wf)
        own = f".github/workflows/{name}"
        if not matches(own, pr_paths):
            problems.append(f"{name}: its own file is not in its paths filter")
        gaps = sorted(f for f in files if not matches(f, pr_paths) and not allowed(name, f))
        if show:
            print(f"{name}: reads {len(files)} tracked files, {len(gaps)} outside its filter")
            for f in sorted(files):
                mark = "GAP " if f in gaps else ("ok* " if not matches(f, pr_paths) else "    ")
                chain, at = [], f
                while at in WHY and WHY[at] != "run:" and len(chain) < 8:
                    at = WHY[at]
                    chain.append(at)
                print(f"  {mark}{f}" + (f"  <- {' <- '.join(chain)}" if chain and f not in pr_paths and mark.strip() else ""))
        problems += [f"{name}: reads {f}, which its paths filter does not list" for f in gaps]
    return problems


def load() -> dict[str, dict]:
    return {p.name: yaml.safe_load(p.read_text()) for p in sorted(WORKFLOWS.glob("*.yml"))}


def unlisted(workflows: dict[str, dict], protocol: str) -> list[str]:
    """Workflows a pull request can start that the protocol's table of checks does not name, in backticks."""
    section = re.search(r"^### Checks that must be green\n(.*?)(?=^##|\Z)", protocol, re.S | re.M)
    rows = [line for line in section.group(1).splitlines() if line.startswith("|")] if section else []
    named = set(re.findall(r"`([^`]+)`", "\n".join(rows)))
    if not named:                            # renamed or emptied: say so, never pass on nothing
        return ['meta/PROTOCOL.md: no table found under "### Checks that must be green"']
    return [f'{f}: pull requests start "{wf.get("name", f)}", which the table "Checks that must be green" in '
            "meta/PROTOCOL.md does not name" for f, wf in sorted(workflows.items())
            if "pull_request" in events(wf) and wf.get("name", f) not in named]


# One small repository per way of naming a file: (what, its files, the job, the file whose loss must be a gap).
CASES = [
    ("a dotted import", {"t/run.py": "import lib.deep.mod\n", "lib/deep/mod.py": ""}, "python3 t/run.py", "lib/deep/mod.py"),
    ("from a package import a module", {"t/run.py": "from lib.deep import mod\n", "lib/deep/mod.py": ""}, "python3 t/run.py",
     "lib/deep/mod.py"),
    ("the package's own __init__", {"t/run.py": "from lib import mod\n", "lib/mod.py": "", "lib/__init__.py": ""}, "python3 t/run.py",
     "lib/__init__.py"),
    ("a relative import", {"t/run.py": "import lib.a\n", "lib/a.py": "from . import b\n", "lib/b.py": ""}, "python3 t/run.py", "lib/b.py"),
    ("a relative import from the folder above", {"t/run.py": "import lib.x.a\n", "lib/x/a.py": "from ..y.b import c\n", "lib/y/b.py": ""},
     "python3 t/run.py", "lib/y/b.py"),
    ("working-directory on the step", {"lib/run.py": ""}, {"run": "python3 run.py", "working-directory": "lib"}, "lib/run.py"),
    ("working-directory in the job's defaults", {"lib/run.py": ""},
     {"defaults": {"run": {"working-directory": "./lib"}}, "steps": [{"run": "python3 run.py"}]}, "lib/run.py"),
    ("a cd on an earlier line", {"lib/run.py": ""}, "cd lib\necho hello\npython3 run.py", "lib/run.py"),
    ("a cd up and across", {"lib/run.py": "", "t/a.py": ""}, "cd t\npython3 a.py\ncd ../lib\npython3 run.py", "lib/run.py"),
    ("a cd inside brackets, then back", {"lib/run.py": "", "lib/lib/run.py": ""}, "(cd lib && ls)\npython3 lib/run.py", "lib/run.py"),
    ("a bare pytest where it stands", {"lib/test_a.py": ""}, {"run": "python3 -m pytest -q", "working-directory": "lib"}, "lib/test_a.py"),
    ("python3 -m", {"lib/mod.py": ""}, "python3 -m lib.mod --check", "lib/mod.py"),
    (".iterdir()", {"t/run.py": "[p.read_text() for p in (ROOT / 'docs' / 'x').iterdir()]\n", "docs/x/a.md": ""}, "python3 t/run.py",
     "docs/x/a.md"),
    ("os.listdir()", {"t/run.py": "os.listdir(os.path.join(ROOT, 'docs', 'x'))\n", "docs/x/a.md": ""}, "python3 t/run.py", "docs/x/a.md"),
    ("a folder held in a name", {"t/run.py": "D = ROOT / 'docs' / 'x'\nfor p in D.iterdir(): p.open()\n", "docs/x/a.md": ""},
     "python3 t/run.py", "docs/x/a.md"),
    ("a file name held in a name", {"t/run.py": "N = 'a.md'\nopen(ROOT / 'docs' / 'x' / N)\n", "docs/x/a.md": ""}, "python3 t/run.py", "docs/x/a.md"),
    ("a glob with an f-string", {"t/run.py": "list((ROOT / 'docs').glob(f'{b}-*.md'))\n", "docs/B-1-x.md": ""}, "python3 t/run.py",
     "docs/B-1-x.md"),
]


def self_test() -> int:
    """The check must fail when a filter loses a document its tests read, a module its tests import, or a file a
    shell script reads; and it must not fail on the workflows as they are."""
    global ROOT, FILES, DIRS
    wfs = load()
    assert not check(wfs), "the workflows as committed have gaps; run without --self-test"
    cases = [("sim-twin.yml", "docs/interfaces/ICD-01-mechanical.md"),       # test_icd.py, in pieces
             ("service.yml", "docs/interfaces/ICD-04-service-api.md"),        # one constant with slashes
             ("sim-twin.yml", "docs/decisions/ADR-0027-wall-grows-by-columns.md"),  # .glob("ADR-0027-*.md")
             ("vision-index.yml", "software/recognition/real_eval.py"),       # an import
             ("bom.yml", "human/bench/B-002-pick-rig.md"),                    # .glob(f"{b}-*.md")
             ("fw-board.yml", "simulation/klipper/run.sh")]                  # named in a run: line
    for name, path in cases:
        wf = copy.deepcopy(wfs[name])
        on = events(wf)
        for ev in ("pull_request", "push"):
            if isinstance(on.get(ev), dict) and on[ev].get("paths"):
                keep = [p for p in on[ev]["paths"] if not glob_rx(p).match(path)]
                on[ev]["paths"] = keep + [f"!{path}"] if len(keep) == len(on[ev]["paths"]) else keep
        got = [p for p in check({name: wf}) if path in p]
        assert got, f"no gap reported when {name} stops triggering on {path}"
        print(f"ok: {name} without {path} -> {got[0]}")

    protocol = PROTOCOL.read_text()
    assert not unlisted(wfs, protocol), unlisted(wfs, protocol)
    new = {"new.yml": {"name": "brand new", "on": ["push", "pull_request"]}, "cron.yml": {"name": "nightly", "on": "schedule"}}
    assert [p[:8] for p in unlisted({**wfs, **new}, protocol)] == ["new.yml:"], "a workflow the protocol does not name must fail"
    assert unlisted(wfs, protocol.replace("| Every pull request | `board`, ", "| Every pull request | "))[0].startswith("board.yml")
    assert unlisted(wfs, "no table here"), "a protocol without the table must fail"
    print("ok: a workflow missing from the protocol's table of checks fails")

    assert matches("README.md", ["**/README.md"]) and matches("a/b.md", ["a/**/*.md"]) and not matches("a/b/c", ["a/*"])
    assert check({"w.yml": {"on": {"pull_request": {"paths": ["**", "a?.md"]}}, "jobs": {}}}), "an unreadable pattern must fail"

    real = ROOT, FILES, DIRS
    try:
        with tempfile.TemporaryDirectory() as tmp:
            for i, (what, files, job, path) in enumerate(CASES):
                ROOT, FILES = Path(tmp) / str(i), set(files)
                DIRS = {str(p) for f in FILES for p in Path(f).parents if str(p) != "."}
                python_reads.cache_clear()
                for f, text in files.items():
                    (ROOT / f).parent.mkdir(parents=True, exist_ok=True)
                    (ROOT / f).write_text(text)
                job = {"run": job} if isinstance(job, str) else job
                jobs = {"j": job if "steps" in job else {"steps": [job]}}
                own = ".github/workflows/w.yml"
                rest = [own] + sorted(FILES - {path})
                want = [f"w.yml: reads {path}, which its paths filter does not list"]
                for event, gaps in (({"paths": rest}, want), ({"paths": rest + [path]}, []),
                                    ({"paths-ignore": [path]}, want), ({"paths-ignore": ["other/**"]}, [])):
                    got = check({"w.yml": {"on": {"pull_request": event}, "jobs": jobs}})
                    assert got == gaps, f"{what}, {event}: {got}"
                print(f"ok: {what} (paths and paths-ignore)")
    finally:
        ROOT, FILES, DIRS = real
        python_reads.cache_clear()
    print("self-test ok")
    return 0


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()
    workflows = load()
    missing = unlisted(workflows, PROTOCOL.read_text())
    problems = check(workflows, show="--list" in argv)
    for p in problems:
        print(f"::error::{p}" if "GITHUB_ACTIONS" in os.environ else p)
    for p in missing:
        print(f"::error::{p}" if "GITHUB_ACTIONS" in os.environ else p)
    if missing:
        print("add the workflow's name to that table: to its row of required checks, or as advisory with the reason")
    if problems:
        print(f"{len(problems)} gap(s): add the file to the workflow's `paths` (pull_request and push), or, if it "
              "cannot change the result, add it to ALLOWED in lanes/sys/check_trigger_paths.py with the reason")
    if problems or missing:
        return 1
    print("ok: every path-filtered workflow triggers on the files its steps were found to read, and meta/PROTOCOL.md "
          "names every workflow a pull request can start")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
