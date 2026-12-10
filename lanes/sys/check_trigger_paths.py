#!/usr/bin/env python3
"""Every path-filtered workflow must start when a file its checks read changes (T-0199).

A workflow with a `paths:` filter runs only when a changed file matches it. If a test reads a document the filter
leaves out (say `simulation/twin/test_icd.py` reads ICD-01 and the filter lists only `simulation/twin/**`), a pull
request that edits that document shows green without the test having run. This script finds those reads from the
code and fails on any that the filter does not cover.

    python3 lanes/sys/check_trigger_paths.py              # check every workflow; exit 1 on a gap
    python3 lanes/sys/check_trigger_paths.py --list       # also print, per workflow, every file it was found to read
    python3 lanes/sys/check_trigger_paths.py --self-test  # drop a path from a filter in memory and require a gap

How a read is found (static; nothing is run):

* Entry points are the tokens of each job's `run:` text that name a tracked file or folder (`pytest simulation/twin`,
  `python3 lanes/bom/build_bom.py`, `run.sh cfg gcode`), also after a `cd <dir>` on the same line. A folder means
  every `.py` file under it (what pytest collects). Jobs whose `if:` names only other events are skipped.
* From each Python file: its imports, resolved against its own folder and every folder any visited file puts on
  `sys.path`; `importlib.import_module("x")`; and every path it spells out in string constants, whole
  (`"docs/interfaces/ICD-04-service-api.md"`) or in pieces (`ROOT / "docs" / "decisions"`, `os.path.join(ROOT,
  "docs", ...)`), including `.glob("ADR-0027-*.md")` on such a path. Docstrings and strings with spaces are ignored.
* From each shell script: tokens that name a tracked file, relative to the repository or to the script's folder
  (`$HERE/refuse.gcode`). From a Klipper config: its `[include ...]` lines.

The gaps it may not report are in ALLOWED below, each with its reason. The finding of T-0199 has the audit this
was checked against (every path-filtered workflow traced with strace, lanes/sys/findings/T-0199.md).
"""
from __future__ import annotations

import ast
import re
import shlex
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # board.yml installs it; say so rather than fail obscurely
    sys.exit("check_trigger_paths.py needs PyYAML: pip install pyyaml")

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"

# (workflow, glob of the file read) -> why the filter leaves it out. Keep this short: every line is a way for a
# check to stay green without running.
ALLOWED = {
    ("solidcraft.yml", "cad/**"):
        "a probe of a CAD tool (T-0183): it exports two parts to try the tool on, it checks nothing of cad's; cad's own "
        "workflow checks the parts. Re-running a 10-minute probe on every part change would test nothing new",
    ("sim-twin.yml", "cad/bought/**"):
        "read only under build123d, which this workflow does not install: the one test that needs it skips here "
        "(`test_cads_scan_agrees_on_which_walls_the_posts_block`), and `cad` runs the same scan in `verify()`",
    ("sim-pi-parity.yml", "cad/bought/**"):
        "as sim-twin.yml: Debian's packages have no build123d, so the cad-backed test skips",
    ("sim-twin.yml", "cad/parts/_rack.py"): "imported by pick_head.py only under build123d (see cad/bought/**)",
    ("sim-pi-parity.yml", "cad/parts/_rack.py"): "imported by pick_head.py only under build123d (see cad/bought/**)",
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
    """GitHub's `paths` syntax: `**` crosses folders, `*` and `?` do not."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**", i):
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
    if any(c in rel for c in "*?["):
        rx = glob_rx(rel.replace("**/", "**"))
        return {f for f in FILES if rx.match(f)}
    return {rel} if rel in FILES else set()


# ---------------------------------------------------------------- Python

def _chain(node: ast.AST) -> list[str] | None:
    """The string pieces of `A / "b" / "c"`, `os.path.join(A, "b", "c")` or `A.joinpath("b")`; None if not a path."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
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
        if name in ("Path", "PurePath"):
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


def _docstrings(tree: ast.AST) -> set[int]:
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                ids.add(id(first.value))
    return ids


RUNS_FILE = ("spec_from_file_location", "run_path", "SourceFileLoader", "exec_module")


def python_reads(module: str) -> tuple[set[str], set[str], set[str], set[str], bool]:
    """(files named, Python files run by path, folders named, modules imported, needs build123d) of one file."""
    try:
        tree = ast.parse((ROOT / module).read_text(errors="replace"), module)
    except SyntaxError:
        return set(), set(), set(), set(), False, set()
    skip = _docstrings(tree)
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
        if isinstance(node, ast.Import):
            imports |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            imports.add(node.module.split(".")[0])
        elif isinstance(node, ast.Call):
            f = node.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
            if name in ("import_module", "importorskip") and node.args and isinstance(node.args[0], ast.Constant):
                imports.add(str(node.args[0].value).split(".")[0])
            elif name in RUNS_FILE:
                for a in node.args:
                    pieces = _chain(a)
                    if pieces:
                        take(_resolve(pieces, module), run=True)
                        inside |= {id(n) for n in ast.walk(a)}
            elif name in ("glob", "rglob") and isinstance(f, ast.Attribute) and node.args \
                    and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                base = _chain(f.value)
                if base:                     # a glob on a path we cannot read (a variable) names nothing we know
                    pat = node.args[0].value if name == "glob" else "**/" + node.args[0].value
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


def shell_reads(text: str, here: str, cds: list[str] = (), with_args: bool = False) -> set[str]:
    # A folder counts only where pytest may collect it (`pytest simulation/twin`, parity.sh's `for suite in ...`).
    """Tracked files and folders (with a trailing /) a shell script or a `run:` line names. `with_args`: the
    script is only ever called with arguments, so what it does after `[ "$#" -eq 0 ] || exit 0` never runs."""
    if with_args and ARGS_STOP.search(text):
        text = text[:ARGS_STOP.search(text).start()]
    out: set[str] = set()
    for tok in TOKEN.findall("\n".join(_unmessage(line) for line in text.splitlines())):
        tok = re.sub(r"^\$\{?(HERE|ROOT|REPO|GITHUB_WORKSPACE)\}?/", lambda m: "@here/" if m.group(1) == "HERE" else "", tok)
        if "$" in tok:
            continue
        tok = tok.rstrip(".")
        if tok.startswith("@here/"):
            cands = [norm(f"{here}/{tok[6:]}")]
        else:
            cands = [norm(tok)] + [norm(f"{c}/{tok}") for c in cds] + ([norm(f"{here}/{tok}")] if here else [])
        for c in cands:
            if c and (c in FILES or (c in DIRS and "pytest" in text)):
                out.add(c if c in FILES else c + "/")
                break
    return out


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


def _run_text(wf: dict) -> str:
    return "\n".join(step.get("run") or "" for job in (wf.get("jobs") or {}).values()
                     if _job_runs_on_pull_request(job) for step in job.get("steps") or [])


def entry_points(wf: dict) -> tuple[set[str], set[str]]:
    """(what the `run:` lines name, the shell scripts among them that are called only with arguments)."""
    found: set[str] = set()
    bare: set[str] = set()                   # scripts called at least once with no arguments
    for line in _run_text(wf).splitlines():
        cds = [norm(m.group(1)) for m in re.finditer(r"\bcd\s+([A-Za-z0-9_./-]+)", line)]
        line = re.sub(r"\bcd\s+[A-Za-z0-9_./-]+", " ", line)   # a folder to stand in, not one to run
        found |= shell_reads(line, "", [c for c in cds if c])
        for m in re.finditer(r"([A-Za-z0-9_./-]+\.sh)\b(.*)", _unmessage(line)):
            rest = re.split(r"[;|&]", m.group(2), maxsplit=1)[0].strip()
            if not rest:
                bare.add(norm(m.group(1)) or "")
    scripts = {f for f in found if f.endswith(".sh")}
    return found, scripts - bare


def installs_cad(wf: dict) -> bool:
    return bool(re.search(r"cad/requirements\.txt|build123d", _run_text(wf)))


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
                add([f for f in FILES if f.startswith(item) and f.endswith(".py")], item, True)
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
                add(shell_reads((ROOT / item).read_text(errors="replace"), here, with_args=item in with_args),
                    item, True)
            elif item.endswith(".cfg"):
                add(config_reads(item), item, True)
        # Imports last, so that every folder put on sys.path by a visited file counts (conftest.py and the like).
        still = []
        for importer, name in pending_imports:
            here = str(Path(importer).parent)
            dirs = [here, *sorted(syspath)]
            hits = [f"{d}/{name}.py" for d in dirs if f"{d}/{name}.py" in FILES] \
                + [f"{d}/{name}/__init__.py" for d in dirs if f"{d}/{name}/__init__.py" in FILES]
            if hits:
                if hits[0] not in followed:
                    add([hits[0]], importer, True)
            else:
                still.append((importer, name))   # stdlib, a package, or a folder not seen yet
        if not todo:
            break
        pending_imports = still
    return {f for f in seen if not f.endswith("/") and Path(f).name not in IGNORED}


def filters(wf: dict) -> tuple[list[str] | None, list[str] | None]:
    on = wf.get(True, wf.get("on")) or {}
    if not isinstance(on, dict):
        return None, None
    pr = on.get("pull_request") if "pull_request" in on else False
    push = on.get("push")
    pr_paths = None if pr is False else ((pr or {}).get("paths") if isinstance(pr, dict) else None)
    push_paths = push.get("paths") if isinstance(push, dict) else None
    return (pr_paths if pr is not False else False), push_paths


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


def self_test() -> int:
    """The check must fail when a filter loses a document its tests read, a module its tests import, or a file a
    shell script reads; and it must not fail on the workflows as they are."""
    wfs = load()
    assert not check(wfs), "the workflows as committed have gaps; run without --self-test"
    cases = [("sim-twin.yml", "docs/interfaces/ICD-01-mechanical.md"),       # test_icd.py, in pieces
             ("service.yml", "docs/interfaces/ICD-04-service-api.md"),        # one constant with slashes
             ("sim-twin.yml", "docs/decisions/ADR-0027-wall-grows-by-columns.md"),  # .glob("ADR-0027-*.md")
             ("vision-index.yml", "software/recognition/real_eval.py"),       # an import
             ("fw-board.yml", "simulation/klipper/run.sh")]                  # named in a run: line
    for name, path in cases:
        import copy
        wf = copy.deepcopy(wfs[name])
        on = wf.get(True, wf.get("on"))
        for ev in ("pull_request", "push"):
            if isinstance(on.get(ev), dict) and on[ev].get("paths"):
                keep = [p for p in on[ev]["paths"] if not glob_rx(p).match(path)]
                on[ev]["paths"] = keep + [f"!{path}"] if len(keep) == len(on[ev]["paths"]) else keep
        got = [p for p in check({name: wf}) if path in p]
        assert got, f"no gap reported when {name} stops triggering on {path}"
        print(f"ok: {name} without {path} -> {got[0]}")
    print("self-test ok")
    return 0


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()
    problems = check(load(), show="--list" in argv)
    for p in problems:
        print(f"::error::{p}" if "GITHUB_ACTIONS" in __import__("os").environ else p)
    if problems:
        print(f"{len(problems)} gap(s): add the file to the workflow's `paths` (pull_request and push), or, if it "
              "cannot change the result, add it to ALLOWED in lanes/sys/check_trigger_paths.py with the reason")
        return 1
    print("ok: every path-filtered workflow triggers on the files its steps were found to read")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
