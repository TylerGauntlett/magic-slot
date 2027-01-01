#!/usr/bin/env python3
"""The order point, line by line (ADR-0023 decision 3; T-0138).

Prints OP-1 to OP-14, each one of:
  met        the files (and, where given, the CI runs at one commit) show it
  not met    with the reason
  by hand    what a person or a cold reader must look at; the script can show only part of it

The synthesizer pastes this into `human/REVIEW.md` section 3 every run ("not reached" and the unmet lines) and
declares the order point only from a run of the `order point` workflow, whose summary is this output at one commit
(ADR-0023 decision 5). Run on a laptop or in a session, the CI lines say "by hand" unless `--runs` is given.

  python3 meta/order_point.py                         files only; OP-2 and the CI halves of OP-3 to OP-12 by hand
  python3 meta/order_point.py --runs runs.json        with the gate's runs at one commit (the workflow writes it)
  python3 meta/order_point.py --assembly cad/out/blueprint/assembly.json   with cad's manifest (OP-3, OP-4)
  python3 meta/order_point.py --collide collide.json  with the sweep's output (OP-6; the workflow takes demo's artifact)
  python3 meta/order_point.py --guide-pin guide-pin.json   with lanes/fw/guide_pin.py's result (OP-10, T-0329)
  python3 meta/order_point.py --off-main              let OP-2 read runs at a commit not on main (never declares)
  python3 meta/order_point.py --json out.json         also write the lines as JSON
  python3 meta/order_point.py --collect SHA BRANCH runs.json SINCE   (workflow only) wait for the gate's runs on
                                                      BRANCH created at or after SINCE (UTC, ISO 8601), write runs.json
  python3 meta/order_point.py --test                  self-test

Every line fails closed (T-0215): an input that is missing, empty, renamed or not in a known form reads `not met`
(or `by hand` where a person must look anyway), never `met`. `--test` holds one case per way a line used to read
`met` wrongly.

Exit code: 0 while G2 is not ticked (report only, T-0138). Once G2 is ticked, 1 if any line is `not met`: from then
on a red line is something to fix, not a forecast. `by hand` never fails.
"""
import contextlib
import csv
import io
import json
import re
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "meta"))
sys.path.insert(0, str(ROOT / "lanes" / "qa"))
sys.path.insert(0, str(ROOT / "demo"))

MET, NOT, HAND = "met", "not met", "by hand"
REPO = "TylerGauntlett/magic-slot"

# OP-2's hardware gate (ADR-0023 decision 3, meta/PHASES.md F3) as (label, workflow file, job names that must pass;
# None = every job that ran). Jobs of a called workflow are named "<caller job> / <job>" by GitHub.
GATE = [
    ("board", "board.yml", None),
    ("cad", "demo.yml", ["cad / build"]),
    ("sim twin", "sim-twin.yml", None),
    ("sim-klipper", "sim-klipper.yml", None),
    ("service", "service.yml", None),
    ("vision real", "vision-real.yml", None),
    ("demo build", "demo.yml", ["build"]),
    ("demo collide", "demo.yml", ["collide"]),
    ("end-to-end suite (sim e2e)", "sim-e2e.yml", None),
]
# Not OP-2, read by OP-10 (lanes/qa/release_checks.py): the firmware's checks in release/MANIFEST.md, and the service's
# own install (T-0387).
EXTRA = [
    ("fw-board", "fw-board.yml", None),
    ("fw-pi-install", "fw-pi-install.yml", None),
    ("service install", "service-install.yml", None),
]
WORKFLOWS = sorted({w for _, w, _ in GATE + EXTRA})


def dispatch_problems(text=None, workflow_dir=None):
    """Where order-point.yml's dispatch list and WORKFLOWS differ, and which of them cannot be dispatched (T-0387): [] when
    neither. A workflow waited for but never dispatched costs the whole wait and then reads `did not run`."""
    folder = Path(workflow_dir or ROOT / ".github" / "workflows")
    text = text if text is not None else (folder / "order-point.yml").read_text()
    m = re.search(r"^\s*for wf in (.*?); do$", text, re.M | re.S)
    if not m:
        return ["order-point.yml has no `for wf in …; do` list"]
    sent = set(m.group(1).replace("\\\n", " ").split())
    out = [f"{w} is read but not dispatched" for w in WORKFLOWS if w not in sent]
    out += [f"{w} is dispatched but not read" for w in sorted(sent - set(WORKFLOWS))]
    for w in WORKFLOWS:
        p = folder / w
        if not p.exists() or not re.search(r"^  workflow_dispatch:", p.read_text(), re.M):
            out.append(f"{w} is missing or has no workflow_dispatch trigger")
    return out


def rel(p):
    return Path(p).relative_to(ROOT).as_posix()


# ---------------------------------------------------------------- the runs at one commit (written by the workflow)

def gh(*args):
    out = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
    if out.returncode:
        raise RuntimeError(out.stderr.strip() or out.stdout.strip())
    return json.loads(out.stdout) if out.stdout.strip() else None


def pick_run(workflow_runs, sha, branch, since):
    """The newest run of one workflow on BRANCH at SHA created at or after SINCE (ISO 8601, UTC), or None.

    A run created before SINCE belongs to an earlier order-point run at the same commit (the throwaway branch's name
    is the same each time), so it is never picked up (T-0215)."""
    mine = [r for r in workflow_runs
            if r.get("head_sha") == sha and r.get("head_branch") == branch and (r.get("created_at") or "") >= since]
    return max(mine, key=lambda r: r["created_at"]) if mine else None


def on_main(sha):
    """True when SHA is the head of main or behind it (GitHub's compare: main is `ahead` of it or `identical`)."""
    try:
        return gh(f"repos/{REPO}/compare/{sha}...main")["status"] in ("ahead", "identical")
    except Exception as e:  # noqa: BLE001  no answer is not "on main"
        print(f"could not compare {sha} with main: {e}", flush=True)
        return False


def collect(sha, branch, path, since, timeout_min=280, poll_s=60):
    """Wait until every gate workflow dispatched on BRANCH since SINCE has finished, then write the runs to PATH."""
    deadline = time.time() + timeout_min * 60
    runs = {}
    while True:
        for wf in WORKFLOWS:
            if wf in runs and runs[wf]["status"] == "completed":
                continue
            found = gh(f"repos/{REPO}/actions/workflows/{wf}/runs?branch={branch}&event=workflow_dispatch&per_page=20")
            r = pick_run(found["workflow_runs"], sha, branch, since)
            if r:
                runs[wf] = {"id": r["id"], "url": r["html_url"], "status": r["status"], "conclusion": r["conclusion"],
                            "head_sha": r["head_sha"], "created_at": r["created_at"]}
        done = [wf for wf in WORKFLOWS if runs.get(wf, {}).get("status") == "completed"]
        print(f"{time.strftime('%H:%M:%S')} {len(done)} of {len(WORKFLOWS)} finished: "
              + ", ".join(f"{wf}={runs.get(wf, {}).get('conclusion') or runs.get(wf, {}).get('status', 'not started')}"
                          for wf in WORKFLOWS), flush=True)
        if len(done) == len(WORKFLOWS) or time.time() > deadline:
            break
        time.sleep(poll_s)
    for wf, r in runs.items():
        if r["status"] == "completed":
            jobs = gh(f"repos/{REPO}/actions/runs/{r['id']}/jobs?per_page=100")["jobs"]
            r["jobs"] = {j["name"]: j["conclusion"] for j in jobs}
    Path(path).write_text(json.dumps({"sha": sha, "branch": branch, "since": since, "on_main": on_main(sha),
                                      "runs": runs}, indent=1))
    return runs


def gate_result(runs, label, wf, jobs):
    """(passed, text) for one gate check from runs.json."""
    r = runs.get(wf)
    if not r:
        return False, f"{label}: no run of {wf} at this commit"
    if r.get("status") != "completed":
        return False, f"{label}: {wf} did not finish ({r.get('status')}) {r.get('url', '')}"
    got = r.get("jobs", {})
    if jobs is None:
        ran = {n: c for n, c in got.items() if c != "skipped"}
        ok = r.get("conclusion") == "success" and bool(ran) and all(c == "success" for c in ran.values())
        why = r.get("conclusion")
    else:
        ok = all(got.get(j) == "success" for j in jobs)
        why = ", ".join(f"{j} {got.get(j, 'missing')}" for j in jobs)
    return ok, f"{label}: {'green' if ok else 'NOT green'} ({why}) {r.get('url', '')}".rstrip()


# ---------------------------------------------------------------- the fourteen lines

def g2_ticked():
    return bool(re.search(r"^- \[x\] \*\*G2\*\*", (ROOT / "human" / "GATES.md").read_text(), re.M | re.I))


def open_conflicts():
    """Conflict rows of docs/interfaces/README.md whose State starts with Open."""
    text = (ROOT / "docs" / "interfaces" / "README.md").read_text()
    sect = text.split("## Conflicts between lanes", 1)[-1].split("\n## ", 1)[0]
    out = []
    for line in sect.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and cells[0].isdigit() and re.match(r"(\*\*)?open", cells[3], re.I):
            out.append(int(cells[0]))
    return out


def op1():
    rows = open_conflicts()
    if g2_ticked() and not rows:
        return MET, "G2 ticked in human/GATES.md; no conflict row open in docs/interfaces/README.md"
    why = [] if g2_ticked() else ["G2 not ticked in human/GATES.md"]
    if rows:
        why.append(f"{len(rows)} conflict rows open in docs/interfaces/README.md ({', '.join(map(str, rows))})")
    return NOT, "; ".join(why)


def op2(runs, on_main=None, off_main=False):
    """The gate green at one commit, and that commit on main (T-0215: a branch's commit is refused unless
    --off-main says so, and then the line says so)."""
    if runs is None:
        return HAND, ("run the `order point` workflow at the commit (Actions, 'order point', Run workflow) and read "
                      "its summary: " + ", ".join(label for label, _, _ in GATE))
    results = [gate_result(runs, *g) for g in GATE]
    bad = [t for ok, t in results if not ok]
    if on_main is not True and not off_main:
        bad.insert(0, "the commit is not shown to be on main (runs.json's on_main is "
                      f"{'absent' if on_main is None else on_main}); --off-main to check a branch")
    if bad:
        return NOT, "; ".join(bad)
    note = "" if on_main is True else " (NOT on main: --off-main given, so this cannot declare the order point)"
    return (MET if on_main is True else NOT), "all green" + note + ": " + "; ".join(t for _, t in results)


def manifest_problems(asm):
    """Why a manifest cannot be judged (empty, or the fields OP-3 and OP-4 read are missing): [] when it can."""
    if not isinstance(asm, dict):
        return ["the manifest is not a JSON object"]
    inst, parts, tot = asm.get("instances"), asm.get("parts"), asm.get("totals")
    why = []
    if not isinstance(inst, list) or not inst:
        why.append("the manifest has no instances")
    if not isinstance(parts, dict) or not parts:
        why.append("the manifest has no parts")
    if why:
        return why
    if not isinstance(tot, dict) or tot.get("instances") != len(inst):
        why.append(f"totals.instances ({(tot or {}).get('instances') if isinstance(tot, dict) else 'absent'}) "
                   f"is not the {len(inst)} instances listed")
    unknown = sorted({str(i.get("part")) for i in inst if not isinstance(i, dict) or i.get("part") not in parts})
    if unknown:
        why.append(f"instances of parts the manifest does not describe: {', '.join(unknown[:6])}")
    nofield = sorted(k for k, v in parts.items() if not isinstance(v, dict) or not v.get("fidelity") or not v.get("kind"))
    if nofield:
        why.append(f"parts with no fidelity or kind: {', '.join(nofield[:6])}{' …' if len(nofield) > 6 else ''}")
    return why


# OP-3's second clause (ADR-0023 Amendment 3, T-0537): a bought part inside the machine that only demo/components.json places has
# no seat in cad's manifest, so something else must hold its place. Component -> what does. One that is not here is `not met`:
# give it a cad reference, or a check and a line here. Parts marked `outside` (a power brick on the floor) need no seat.
HELD = {**dict.fromkeys(("board", "pump", "valve", "tee", "pi", "vacuum-sensor", "regulator", "dc-jack", "x-home-switch"),
                        "lanes/mech/base_layout.py"),
        **dict.fromkeys(("valve-fitting-in", "valve-fitting-out"), "demo/tests/test_models.py"),
        "sd-card": "the Pi it is plugged into (no check of its own)"}


def read_page(components=None, blueprint=None):
    """(components, same_part, problem): the bought parts demo/components.json places, and which of cad's instances is which of them."""
    try:
        comps = json.loads(Path(components or ROOT / "demo" / "components.json").read_text())["components"]
        same = json.loads(Path(blueprint or ROOT / "demo" / "blueprint.json").read_text())["same_part"]
        if not comps or not all(isinstance(e["id"], str) for e in comps):
            raise ValueError("no components")
        return comps, {cid: iid for iid, ids in same.items() for cid in ids}, None
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        return [], {}, f"cannot judge demo/components.json and `same_part` in demo/blueprint.json: {type(e).__name__}: {e}"


def names(ids, n=6):
    return ", ".join(ids[:n]) + (" …" if len(ids) > n else "")


def op3(asm, page=None):
    """Every instance in cad's manifest is designed, and every bought part it does not have is held in its place (`HELD`)."""
    comps, _, unread = page or read_page()
    if unread:
        return NOT, unread
    if asm is None:
        return HAND, ("needs cad's manifest: `python3 cad/build.py`, then --assembly cad/out/blueprint/assembly.json "
                      "(the workflow does this)")
    bad = manifest_problems(asm)
    if bad:
        return NOT, "cannot judge the manifest: " + "; ".join(bad)
    n = len(asm["instances"])
    placeholders = sorted({i["part"] for i in asm["instances"] if asm["parts"][i["part"]]["fidelity"] != "designed"})
    count = sum(1 for i in asm["instances"] if asm["parts"][i["part"]]["fidelity"] != "designed")
    alone = [e["id"] for e in comps if not (e.get("cad") or {}).get("ref") and e.get("outside") is not True]
    loose = [c for c in alone if c not in HELD]
    why = []
    if placeholders:
        why.append(f"{count} of {n} instances not designed yet ({names(placeholders, 8)})")
    if loose:
        why.append(f"{len(loose)} bought parts stand only where demo/components.json puts them, and no check holds the place ({names(loose)})")
    if why:
        return NOT, "; ".join(why)
    return MET, f"all {n} instances designed; the {len(alone)} bought parts that name no seat of cad's are held in place otherwise (`HELD`, ADR-0023 Amendment 3)"


def page_models(asm, comps, same, register_ids):
    """(parts placed by the page's list alone, faults, parts drawn plain over cad's model) for OP-4 (ADR-0023 Amendment 3).

    A part of demo/components.json is cad's when its `cad.ref` or `same_part` names an instance of a bought part: the
    manifest's half of OP-4 has judged that one. Any other must name a model the manifest carries, of its own register row."""
    inst = {i.get("id"): asm["parts"][i["part"]] for i in asm["instances"]}
    models = asm.get("models") if isinstance(asm.get("models"), dict) else {}
    alone, no_model, no_row, over = [], [], [], []
    for e in comps:
        kind, _, ref = ((e.get("cad") or {}).get("ref") or "").partition(":")
        part = inst.get(same.get(e["id"])) or (inst.get(ref) if kind == "instance" else None)
        if part and part["kind"] == "bought":
            if e["id"] not in same and not e.get("model"):
                over.append(e["id"])                      # the page draws this list's plain shape as well (T-0475)
            continue
        alone.append(e["id"])
        model = models.get(e.get("model"))
        if not isinstance(model, dict):
            no_model.append(e["id"])
        elif model.get("bom_id") not in register_ids or model["bom_id"] != e.get("bom_id"):
            no_row.append(e["id"])
    return alone, no_model, no_row, over


def op4(asm, register_ids, page=None):
    """Every bought part has a model with a register row: cad's manifest's, and those only demo/components.json places."""
    comps, same, unread = page or read_page()
    if unread:
        return NOT, unread
    if asm is None:
        return HAND, "needs cad's manifest (as OP-3)"
    bad = manifest_problems(asm)
    if bad:
        return NOT, "cannot judge the manifest: " + "; ".join(bad)
    bought = sorted({i["part"] for i in asm["instances"] if asm["parts"][i["part"]]["kind"] == "bought"})
    if not bought:
        return NOT, "the manifest places no bought part (a machine has motors and rails: the manifest is not read right)"
    no_model = [p for p in bought if not isinstance(asm["parts"][p].get("model"), dict)]
    no_row = [p for p in bought if p not in no_model and (asm["parts"][p]["model"].get("bom_id") or "") not in register_ids]
    alone, page_no_model, page_no_row, over = page_models(asm, comps, same, register_ids)
    why = []
    if no_model:
        why.append(f"{len(no_model)} of {len(bought)} bought parts have no model ({names(no_model)})")
    if no_row:
        why.append(f"{len(no_row)} models name no register row ({names(no_row)})")
    if page_no_model:
        why.append(f"{len(page_no_model)} of {len(alone)} bought parts only demo/components.json draws have no model ({names(page_no_model)})")
    if page_no_row:
        why.append(f"{len(page_no_row)} parts of demo/components.json name a model that is not of their register row ({names(page_no_row)})")
    if why:
        return NOT, "; ".join(why)
    return MET, (f"all {len(bought)} bought parts of cad's manifest and the {len(alone)} only demo/components.json draws have a model and a "
                 f"register row" + (f"; drawn plain over cad's model as well: {names(over)}" if over else ""))


def op5(components=None, blueprint=None):
    """No position is typed twice (ADR-0023 Amendment 2, T-0475): `demo/stated_once.py` finds no coordinate beside a cad reference in
    demo/components.json. A file that is missing or in another form is not met (T-0215)."""
    files = [components or ROOT / "demo" / "components.json", blueprint or ROOT / "demo" / "blueprint.json"]
    try:
        import stated_once
        comps, same = json.loads(Path(files[0]).read_text()), json.loads(Path(files[1]).read_text())["same_part"]
        placed = sum(1 for e in comps["components"] + comps["paths"] if (e.get("cad") or {}).get("ref"))
        twice = stated_once.typed_twice(comps, same)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ImportError) as e:
        return NOT, f"cannot judge demo/components.json and `same_part` in demo/blueprint.json: {type(e).__name__}: {e}"
    if not placed or not same:
        return NOT, "no part in demo/components.json takes its place from cad, or `same_part` is empty: nothing to judge"
    if twice:
        return NOT, f"{len(twice)} positions typed beside cad's: {'; '.join(twice[:3])}{' …' if len(twice) > 3 else ''}"
    return MET, f"no position is typed twice: all {placed} parts and runs that cad places take their place from cad"


# OP-6 reads these fields of the sweep's own output, `collide.json` (the `collide` artifact of demo's run at the
# commit), never the sweep's source (T-0215). They are the four of ADR-0023 Amendment 1, which the sweep writes since T-0222,
# and `as_bought`, which it writes since T-0554 (T-0567). One that is missing is `not met`.
COLLIDE_FIELDS = {
    "drawn_retriever": "true when every moving body is a drawn part or bought model, none an envelope box",
    "bought_obstacles": "how many bought parts stand as obstacles (must be more than 0)",
    "interferences": "the interferences found (must be an empty list)",
    "accepted": "interferences let through as known exceptions (must be an empty list: an exception is not a pass)",
    "as_bought": "the bought parts at their real shapes, with the fields of AS_BOUGHT_FIELDS",
}
AS_BOUGHT_FIELDS = {      # field of `as_bought` -> its type; simulation/blueprint/as_bought.py `check()` writes them
    "parts": int,             # how many bought parts were set at their real shape (must be more than 0)
    "interferences": list,    # what no table there allows (must be empty)
    "stale": list,            # entries of its tables that nothing meets any more (must be empty)
    "missing": list,          # models that stand nowhere in the machine (must be empty)
    "allowed": list,          # pairs let through: drawn threads, which are no misfit, and misfits a task owns, which are not a pass
    "boxes": list,            # bought parts still drawn as a box (named, never a reason)
    "assumed": dict,          # bought parts with something of their size nobody has read (named, never a reason)
}
THREAD = "a thread in its hole"      # how as_bought.py's `why` opens for a screw thread drawn as a plain cylinder


def collide_rows(key, rows):
    """One reason for a non-empty `interferences` or `accepted` list, grouped by what met what.

    The sweep writes one row per sampled move segment, so one accepted exception showed as "2960 accepted exceptions"
    in run 48686220295 (T-0225). The line's state does not change; only the count it gives is of distinct pairs."""
    pairs = {}
    for r in rows:
        if isinstance(r, dict):
            k = (str(r.get("envelope", "?")), str(r.get("part", "?")), str(r.get("owner", "")))
        else:
            k = ("?", "?", "")
        pairs[k] = pairs.get(k, 0) + 1
    word = "interference" if key == "interferences" else "accepted exception"
    shown = ", ".join(f"{e} × {p}" + (f" (owner {o})" if o else "") + f": {n} rows"
                      for (e, p, o), n in sorted(pairs.items(), key=lambda kv: -kv[1])[:5])
    more = f" …" if len(pairs) > 5 else ""
    return (f"{len(pairs)} {word}{'' if len(pairs) == 1 else 's'} in collide.json over {len(rows)} sampled "
            f"rows ({shown}{more})")


def is_thread(row):
    """A drawn thread in its hole, owned by a lane. Anything else that was let through is a misfit, a row in another form too."""
    if not isinstance(row, dict):
        return False
    owner = row.get("owner")
    return isinstance(owner, str) and bool(owner) and not owner.startswith("T-") and str(row.get("why", "")).startswith(THREAD)


def as_bought_problems(a):
    """Why the check of the bought parts at their real shapes does not carry OP-6; empty when it does (T-0567)."""
    if not isinstance(a, dict):
        return ["as_bought is not a JSON object"]
    why = []
    missing = [k for k in AS_BOUGHT_FIELDS if k not in a]
    if missing:
        why.append(f"as_bought has no {', '.join(missing)}")
    wrong = [k for k, t in AS_BOUGHT_FIELDS.items() if k in a and (not isinstance(a[k], t) or isinstance(a[k], bool))]
    if wrong:
        why.append(f"as_bought is in another form ({', '.join(wrong)})")
    ok = {k: v for k, v in a.items() if k not in wrong}
    if ok.get("parts", 1) < 1:
        why.append("no bought part was set at its real shape (as_bought.parts is 0)")

    def pair(h):
        if not isinstance(h, dict):
            return "a row in another form"
        return f"{h.get('part', '?')} × {h.get('meets', '?')}" + (f" (owner {h['owner']})" if h.get("owner") else "")
    for rows, show, one, many in (
            (ok.get("interferences", []), pair, "bought part at its real shape meets another part",
             "bought parts at their real shapes meet another part"),
            ([h for h in ok.get("allowed", []) if not is_thread(h)], pair, "known misfit let through (an exception is not a pass)",
             "known misfits let through (an exception is not a pass)"),
            (ok.get("stale", []), str, "allowed entry that nothing meets any more", "allowed entries that nothing meets any more"),
            (ok.get("missing", []), str, "model that stands nowhere", "models that stand nowhere")):
        if rows:
            why.append(f"{len(rows)} {one if len(rows) == 1 else many}: {names([show(x) for x in rows])}")
    return why


def rests_on(a):
    """The clause of OP-6's line that says what the sweep took on trust; empty when the sweep does not say."""
    if not (isinstance(a, dict) and isinstance(a.get("boxes"), list) and isinstance(a.get("assumed"), dict)):
        return ""
    return f"; rests on {len(a['boxes'])} bought parts still drawn as a box and {len(a['assumed'])} with an [assumed] size"


def op6(runs, collide=None):
    """The full sweep, judged from what the sweep wrote: drawn parts moving, bought parts standing, nothing hit."""
    if collide is None:
        return NOT, ("no collide.json read (--collide; the workflow takes it from demo's `collide` artifact at the "
                     "commit): the sweep's output is what OP-6 is judged on")
    if not isinstance(collide, dict):
        return NOT, "collide.json is not a JSON object"
    why = []
    missing = [k for k in COLLIDE_FIELDS if k not in collide]
    if missing:
        why.append(f"collide.json has no {', '.join(missing)} (ADR-0023 Amendment 1: a missing field is "
                   "not met)")
    if "drawn_retriever" in collide and collide["drawn_retriever"] is not True:
        why.append("the sweep moved envelope boxes, not the retriever's drawn parts (drawn_retriever is "
                   f"{collide['drawn_retriever']!r})")
    if "bought_obstacles" in collide:
        b = collide["bought_obstacles"]
        if not (isinstance(b, int) and not isinstance(b, bool) and b > 0):
            why.append(f"bought parts are not obstacles (bought_obstacles is {b!r})")
    for k in ("interferences", "accepted"):
        if k in collide:
            v = collide[k]
            if not isinstance(v, list):
                why.append(f"{k} is not a list")
            elif v:
                why.append(collide_rows(k, v))
    if "as_bought" in collide:
        why += as_bought_problems(collide["as_bought"])
    rests = rests_on(collide.get("as_bought"))
    if runs is not None:
        ok, text = gate_result(runs, "collide", "demo.yml", ["collide"])
        if not ok:
            why.append(text)
    if why:
        return NOT, "; ".join(why) + rests
    if runs is None:
        return HAND, ("collide.json shows drawn parts swept with bought parts standing and nothing hit; read `collide` "
                      "at the commit (OP-2's run) to know it is that commit's sweep" + rests)
    return MET, (f"collide green on drawn parts with {collide['bought_obstacles']} bought parts as obstacles, "
                 f"no interference, no accepted exception{rests}")


# OP-7: a lane report's "not yet in the blueprint" note, in every wording the reports have used (T-0512; the list and where
# each stands is in lanes/sys/findings/T-0512.md). Matched on one paragraph, list entry or table row at a time, with line
# breaks and Markdown emphasis taken out. A new wording is added here and to NOTE_CASES, which `--test` plants.
_SHOWS = r"(?:blueprint|demo|walk-through)"
NOT_SHOWN = [re.compile(p, re.I) for p in (
    rf"\bnot (?:yet |all |fully )*(?:(?:shown|drawn|visible|placed) )?(?:yet )?in the (?:3D )?{_SHOWS}\b(?!'s? | lane)",
    rf"\b{_SHOWS}\b[^.;|]{{0,40}}\b(?:does|do) not (?:yet )?(?:show|draw)\b",
    rf"\b{_SHOWS}\b[^.;|]{{0,40}}\bstill (?:shows?|draws?)\b",
    rf"\b{_SHOWS} is (?:still )?behind\b",
    r"\bnot (?:yet |all |fully )*drawn\b(?! up\b)|\bundrawn\b|\b(?:nothing|none)\b[^.;|]{0,20}\b(?:is|are) (?:yet )?drawn\b",
    r"\bstill (?:\w+ ){0,3}box(?:es)?\b",
)]
NOT_SHOWN_HEADING = re.compile(r"\b(?:does|do) not (?:yet )?show\b|\bnot (?:yet )?(?:shown|drawn)\b|\bnot yet in the\b", re.I)
BENCH_ROW = re.compile(r"\|?\s*\[?B-\d{3}\b")      # a line about a bench request: its rig's parts are not in the machine
DATED_NOTE = re.compile(r">\s*\*\*[^*]*\b20\d\d-\d\d-\d\d\b")
EMPTY_ENTRY = re.compile(r"(?:none|nothing)(?: left)?(?: since [^.]*| \([^)]*\))?\.?", re.I)


NOTE_CASES = (
    "It is not yet shown in the blueprint.", "Not shown in the blueprint", "That is not in the demo yet.",
    "The blueprint does not show it, so the headline is not done.", "The demo does not draw the real parts until T-0079.",
    "The 3D demo and the twin still show the earlier shell.", "So the demo still shows the belt.", "The blueprint is behind.",
    "Not drawn yet (cad).", "Five parts not drawn yet.", "Not drawn in CAD, not built", "The channels are still undrawn.",
    "Nothing of this is drawn yet.", "None is drawn yet.", "13 parts are still boxes or cylinders.",
    "The retriever is still eleven hatched boxes.")


def report_units(text):
    """A lane report as (line number, kind, text): kind is `heading`, `lead` (a line that is bold from end to end), `dated`
    (a block quote opening with a bold, dated label, above the report's first `## `) or `text`. List entries and table rows
    stand alone; wrapped lines are joined."""
    out, header, prev = [], True, None
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            prev = None
            continue
        quoted = line.startswith(">")
        body = re.sub(r"[*`]", "", line.lstrip("> ")).strip()
        if re.match(r"#+ ", line):
            header = header and not line.startswith("## ")
            out.append([n, "heading", line])
            prev = None
        elif prev == "dated" and quoted:
            continue                                      # the rest of a dated note's block
        elif header and prev is None and DATED_NOTE.match(line):
            out.append([n, "dated", body])
            prev = "dated"
        elif re.fullmatch(r"\*\*[^*]+\*\*:?", line) and prev is None:
            out.append([n, "lead", body])
            prev = None
        elif prev == "text" and body and not re.match(r"(?:[-*+]|\d+\.) |\|", line.lstrip("> ")):
            out[-1][2] += " " + body
        else:
            out.append([n, "text", re.sub(r"^(?:[-*+]|\d+\.) ", "", body)])
            prev = "text"
    return [tuple(u) for u in out]


def not_shown_notes(text):
    """[(line, words)]: where a lane report says today that something is not in the blueprint (OP-7, T-0512).

    Read everywhere but in the dated notes above the first `## `, which are history and may quote the words, and in a row
    that opens with a bench request, whose rig is not part of the machine. In a section headed "What it does not show yet"
    (or alike), what stands under "**Part of a headline decision:**" counts whatever its words, what stands under
    "**Details…**" never does, and a list entry under any other label counts."""
    def said(body):
        """The matching words with a little of what stands around them, or None."""
        if BENCH_ROW.match(body) and not re.search(rf"\b{_SHOWS}\b", body, re.I):
            return None
        m = next(filter(None, (p.search(body) for p in NOT_SHOWN)), None)
        return m and body[max(0, m.start() - 40):m.end() + 40].strip()

    notes, section, lead = [], 0, None
    for n, kind, body in report_units(text):
        if kind == "heading":
            level = len(body) - len(body.lstrip("#"))
            if section and level > section:
                lead = body.lstrip("# ")
            else:                                         # the section's level, 0 outside one
                section, lead = level if NOT_SHOWN_HEADING.search(body) else 0, None
            continue
        if kind == "dated":
            continue
        if kind == "lead":
            lead = body
            if said(body) and not re.match(r"details\b", body, re.I):
                notes.append((n, said(body)))
            continue
        if section and lead and re.match(r"details\b", lead, re.I):
            continue
        entry = re.match(r"\s*(?:>\s*)*(?:[-*+]|\d+\.) ", text.splitlines()[n - 1])
        listed = section and ((lead and re.match(r"part of a headline\b", lead, re.I)) or entry)
        if said(body) or (listed and not EMPTY_ENTRY.fullmatch(body)):
            notes.append((n, said(body) or body[:80]))
    return notes


def op7(tasks=None, review=None, records=None, digest=None):
    """Tasks named in REVIEW.md section 0's override table are done; no report (`not_shown_notes`) or digest says the blueprint is behind.
    A named task that is not on the board counts as not done (T-0215)."""
    import board
    tasks = tasks if tasks is not None else board.load()[0]
    review = review if review is not None else (ROOT / "human" / "REVIEW.md").read_text()
    if records is None:
        records = {rel(p): p.read_text() for p in sorted((ROOT / "lanes").glob("*/RECORD.md"))}
    digest = digest if digest is not None else (ROOT / "sync" / "DIGEST.md").read_text()
    sect = review.split("## 0.", 1)[-1].split("\n## 1.", 1)[0]
    named = sorted({t for line in sect.splitlines() if re.match(r"\s*\|\s*O-\d+\s*\|", line)
                    for t in re.findall(r"T-\d{4}", line)})
    open_ = [t for t in named if t in tasks and tasks[t].get("status") not in ("done", "dropped")]
    ghost = [t for t in named if t not in tasks]
    why = []
    if open_:
        why.append(f"{len(open_)} of {len(named)} tasks named in REVIEW.md section 0's override table are not done "
                   f"({', '.join(open_)})")
    if ghost:
        why.append(f"{len(ghost)} tasks named in the override table are not on the board, so not done ({', '.join(ghost)})")
    for f, text in records.items():
        notes = not_shown_notes(text)
        if notes:
            why.append(f"{f} says something is not yet in the blueprint: "
                       + ", ".join(f"line {n} \"…{words}…\"" for n, words in notes[:3])
                       + (f" and {len(notes) - 3} more" if len(notes) > 3 else ""))
    if not records:
        why.append("no lane report was read")
    if re.search(r"blueprint is behind", digest, re.I):
        why.append("sync/DIGEST.md has a 'blueprint is behind' line")
    if not named:
        why.append("no override table found in human/REVIEW.md section 0")
    return (NOT, "; ".join(why)) if why else (MET, f"all {len(named)} override tasks done; no 'behind' note")


def op12(runs):
    import release_checks as rc
    known, _ = rc.register()
    unknown = {}
    for f in ("B-001-recognition-bench.md", "B-002-pick-rig.md"):
        p = ROOT / "human" / "bench" / f
        for n, line in enumerate(p.read_text().splitlines(), 1):
            for m in rc.PART_ID.finditer(line):
                pid = f"{m.group(1)}-{m.group(2)}"
                if pid not in known:
                    unknown.setdefault(pid, []).append(f"{f}:{n}")
    why = []
    if unknown:
        why.append("B-001/B-002 cite IDs with no register row: " + ", ".join(f"{k} ({v[0]})" for k, v in unknown.items()))
    # P-003 to P-007: the bench's printed parts. They pass `cad` when cad's run at the commit is green.
    if runs is not None:
        ok, text = gate_result(runs, "cad", "demo.yml", ["cad / build"])
        if not ok:
            why.append(text)
    if why:
        return NOT, "; ".join(why)
    if runs is None:
        return HAND, "B-001 and B-002 cite only register rows; P-003 to P-007 pass `cad`: read cad at the commit (OP-2)"
    return MET, "B-001 and B-002 cite only register rows; cad green at the commit"


BENCH_STATES = ("requested", "passed", "failed", "measured")   # meta/templates and thresholds.md section 9
STATUS = re.compile(r"(?:^|·)\s*Status:[ \t]*(.*?)[ \t]*$", re.M)


def bench_status(text):
    """(status, problem): the one `Status:` in a bench file's first six lines, exact and known, or why not (T-0215)."""
    found = STATUS.findall("\n".join(text.splitlines()[:6]))
    if not found:
        return None, "no `Status:` in its first six lines"
    if len(found) > 1:
        return None, f"{len(found)} `Status:` entries in its first six lines"
    s = found[0]
    if s not in BENCH_STATES:
        return None, f"status {s!r} is not one of {', '.join(BENCH_STATES)}"
    return s, None


def op13(bench_dir=None):
    files = sorted(Path(bench_dir or ROOT / "human" / "bench").glob("B-*.md"))
    waiting, used, odd = [], [], []
    for p in files:
        s, problem = bench_status(p.read_text())
        if problem:
            odd.append(f"{p.name} ({problem})")
        elif s == "failed":
            waiting.append(f"{p.name} (failed)")
        elif s in ("measured", "passed"):
            used.append(p.name)
    why = []
    if odd:
        why.append("bench files whose status cannot be read, so may hold an unused result: " + ", ".join(odd))
    if waiting:
        why.append("bench results not yet used: " + ", ".join(waiting))
    if why:
        return NOT, "; ".join(why)
    if not files:
        return NOT, "no bench file found in human/bench/ (B-001 and B-002 at least are expected)"
    if used:
        return HAND, (f"{', '.join(used)} have a verdict: check each measured value replaced its [assumed] one "
                      "(ADR-0021 decision 1.2)")
    return MET, f"all {len(files)} bench files are `requested`: no result in hand (met emptily)"


def op14():
    review = (ROOT / "human" / "REVIEW.md").read_text()
    sect = review.split("## 3.", 1)[-1].split("\n## 4.", 1)[0]
    declared = re.search(r"order point (is )?reached", sect, re.I) and not re.search(r"not reached", sect, re.I)
    if declared:
        return HAND, ("a declaration is in human/REVIEW.md section 3: check it lists every open risk whose test needs "
                      "bought parts (docs/risks.md) and the [assumed] rows of lanes/qa/thresholds.md, with the order lines at risk")
    return HAND, ("written at declaration (ADR-0023 decision 5): the unproven list is ADR-0023 decision 6; per-line marks "
                  "in human/orders/order-03-one-order.md. Nothing to check until the other thirteen are met")


def with_guide_pin(line, pin, runs=None):
    """OP-10's (state, reason) with the guide release that install.sh fetches added (T-0329): `pin` is what
    lanes/fw/guide_pin.py --json wrote. Anything but its `same` is not met; no result is by hand, or not met beside runs."""
    state, why = line
    if pin is None:
        text = "whether the pinned guide release is what release/guide/ builds was not checked (lanes/fw/guide_pin.py)"
        return (state if state == NOT else HAND if runs is None else NOT), f"{why}; {text}"
    got = pin if isinstance(pin, dict) else {}
    text = str(got.get("why") or "guide-pin.json gives no reason")
    if got.get("state") == "same" and got.get("differs") == []:
        return state, f"{why}; {text}"
    named = got.get("differs")
    files = ", ".join(str(d).split(":")[0] for d in named) if isinstance(named, list) else ""
    return NOT, f"{why}; the pinned guide release is not shown to be today's: {text}{f' ({files})' if files else ''}"


def lines(runs=None, asm=None, collide=None, on_main=None, off_main=False, guide_pin=None):
    import release_checks as rc
    known, _ = rc.register()
    rel_lines = {k: (s, w) for k, s, w in rc.order_point(rc.skeleton_guides(), runs=runs, asm=asm)}
    out = [("OP-1", "Interfaces frozen; the whole process passes in simulation", *op1()),
           ("OP-2", "The hardware gate is green at one commit of main", *op2(runs, on_main, off_main)),
           ("OP-3", "No part is a box: every instance is designed", *op3(asm)),
           ("OP-4", "Every bought part is drawn as the part it is", *op4(asm, known)),
           ("OP-5", "Every position is stated once", *op5()),
           ("OP-6", "The full clearance sweep passes", *op6(runs, collide)),
           ("OP-7", "The blueprint shows every headline decision and everything Tyler asked for", *op7()),
           ("OP-8", "One priced parts list", *rel_lines["OP-8"]),
           ("OP-9", "Print set and print plan", *rel_lines["OP-9"]),
           ("OP-10", "Firmware and Pi software at draft in release/", *with_guide_pin(rel_lines["OP-10"], guide_pin, runs)),
           ("OP-11", "The three guides cover every part", *rel_lines["OP-11"]),
           ("OP-12", "The bench tests can start the day the parts arrive", *op12(runs)),
           ("OP-13", "Every bench result already in hand is used", *op13()),
           ("OP-14", "What stays unproven is written down for Tyler", *op14())]
    return out


def render(out, sha=None):
    n = {s: sum(1 for *_, st, _ in out if st == s) for s in (MET, NOT, HAND)}
    head = f"# Order point (ADR-0023) at {sha or 'the working tree'}, {date.today().isoformat()}"
    rows = [head, "",
            f"**{'Reached' if n[NOT] == 0 and n[HAND] == 0 else 'Not reached'}**: {n[MET]} met, {n[NOT]} not met, "
            f"{n[HAND]} by hand. G2 {'ticked' if g2_ticked() else 'not ticked'}"
            f"{'' if g2_ticked() else ' (report only: exit 0)'}.", "",
            "| Line | Must be true | State | Why |", "| --- | --- | --- | --- |"]
    for op, what, st, why in out:
        rows.append(f"| {op} | {what} | {'**' + st + '**' if st == NOT else st} | {why.replace('|', '/')} |")
    if n[NOT] == 0 and n[HAND]:
        rows += ["", "Every mechanical line is met: the `by hand` lines decide the declaration (ADR-0023 decision 5)."]
    return "\n".join(rows)


def self_test():
    """The parsers catch what they claim to, on made-up inputs (no network)."""
    runs = {"runs": {
        "board.yml": {"status": "completed", "conclusion": "success", "jobs": {"validate task board": "success"}},
        "demo.yml": {"status": "completed", "conclusion": "failure",
                     "jobs": {"cad / build": "success", "build": "success", "collide": "failure", "pictures": "skipped"}},
        "sim-twin.yml": {"status": "in_progress", "conclusion": None},
    }}["runs"]
    assert gate_result(runs, "board", "board.yml", None)[0]
    assert gate_result(runs, "cad", "demo.yml", ["cad / build"])[0]
    assert not gate_result(runs, "collide", "demo.yml", ["collide"])[0]
    assert not gate_result(runs, "twin", "sim-twin.yml", None)[0]
    assert "no run" in gate_result(runs, "service", "service.yml", None)[1]
    st, why = op2(runs)
    assert st == NOT and "collide" in why and "service" in why and "board" not in why, why
    asm = {"totals": {"instances": 3, "instances_placeholder": 1},
           "instances": [{"part": "a"}, {"part": "b"}, {"part": "c"}],
           "parts": {"a": {"kind": "bought", "fidelity": "designed", "model": {"bom_id": "S-001"}},
                     "b": {"kind": "bought", "fidelity": "placeholder"},
                     "c": {"kind": "printed", "fidelity": "designed"}}}
    st, why = op3(asm)
    assert st == NOT and "1 of 3 instances not designed yet (b)" in why, why
    page = ([{"id": "a-1", "bom_id": "S-001", "cad": {"ref": "envelope:a"}}], {"a-1": "a"}, None)     # cad's a, by same_part
    st, why = op4(asm, {"S-001"}, page)
    assert st == NOT and "1 of 2 bought parts have no model (b)" in why, why
    assert op4(asm, set(), page)[1].count("name no register row") == 1
    # T-0537: a part only demo/components.json places counts: in OP-4 by its model, in OP-3 by what holds its place
    whole = {"totals": {"instances": 2}, "instances": [{"id": "a", "part": "a"}, {"id": "c", "part": "c"}], "parts": asm["parts"],
             "models": {"kvp04": {"bom_id": "S-007"}}}
    rows = {"S-001", "S-007"}
    def with_part(**e):   # noqa: E306
        got = ([*page[0], {"id": "pump", "bom_id": "S-007", **e}], page[1], None)
        return op3(whole, got), op4(whole, rows, got)
    assert op3(whole, page)[0] == MET and op4(whole, rows, page)[0] == MET          # without the planted part
    assert [st for st, _ in with_part(model="kvp04")] == [MET, MET]
    for planted in ({}, {"model": None}, {"model": "gone"}, {"cad": {"ref": "envelope:a"}}, {"cad": {"ref": "instance:c"}},
                    {"cad": {"ref": "instance:gone"}}):                                # c is printed: cad's box, not cad's part
        three, four = with_part(**planted)
        assert three[0] == MET and four[0] == NOT and "1 of 1 bought parts only demo/components.json draws have no model (pump)" in four[1], (planted, four)
    assert with_part(model="kvp04", bom_id="S-001")[1][0] == NOT                    # another part's model
    assert op4({**whole, "models": {"kvp04": {"bom_id": "S-999"}}}, rows, ([{"id": "pump", "bom_id": "S-999", "model": "kvp04"}], {}, None))[0] == NOT
    assert op4({k: v for k, v in whole.items() if k != "models"}, rows, ([{"id": "pump", "bom_id": "S-007", "model": "kvp04"}], {}, None))[0] == NOT
    st, why = with_part(cad={"ref": "instance:a"})[1]                                # cad's part, drawn twice: said, not a fault
    assert st == MET and "drawn plain over cad's model as well: pump" in why, why
    three, four = with_part(id="fan", model="kvp04")
    assert three[0] == NOT and "(fan)" in three[1] and four[0] == MET, three         # nothing holds its place
    assert with_part(id="fan", model="kvp04", outside=True)[0][0] == MET
    assert with_part(id="fan", model="kvp04", cad={"ref": "envelope:a"})[0][0] == MET
    # ... and `HELD` names only parts of the page, held by a file that names them
    held = {e["id"] for e in read_page()[0]}
    for cid, by in HELD.items():
        assert cid in held, f"HELD names {cid}, which demo/components.json does not place"
        text = (ROOT / by).read_text() if by.endswith(".py") else None
        assert text is None or f'"{cid}"' in text or cid.startswith("valve-fitting-") and "valve-fitting-{side}" in text, (cid, by)
    # T-0225: the fail-closed cases T-0215's finding describes, which its merge (#243) did not carry.
    import tempfile
    green = {wf: {"status": "completed", "conclusion": "success", "url": "u",
                  "jobs": {"validate task board": "success", "cad / build": "success", "build": "success",
                           "collide": "success"}} for wf in WORKFLOWS}
    # collect's `since`: only runs on the branch at the SHA created at or after it, the newest of those
    wr = [{"id": 1, "head_sha": "s", "head_branch": "op/s", "created_at": "2026-12-11T00:50:00Z"},
          {"id": 2, "head_sha": "s", "head_branch": "op/s", "created_at": "2026-12-11T00:59:13Z"},
          {"id": 3, "head_sha": "s", "head_branch": "op/s", "created_at": "2026-12-11T01:00:00Z"},
          {"id": 4, "head_sha": "t", "head_branch": "op/s", "created_at": "2026-12-11T01:05:00Z"},
          {"id": 5, "head_sha": "s", "head_branch": "main", "created_at": "2026-12-11T01:06:00Z"}]
    assert pick_run(wr, "s", "op/s", "2026-12-11T00:56:26Z")["id"] == 3
    assert pick_run(wr, "s", "op/s", "2026-12-11T01:01:00Z") is None
    # T-0387: what order-point.yml dispatches is what is waited for and read, the service's install among it
    assert "service-install.yml" in WORKFLOWS and dispatch_problems() == [], dispatch_problems()
    yml = (ROOT / ".github" / "workflows" / "order-point.yml").read_text()
    assert dispatch_problems(yml.replace(" service-install.yml", "")) == ["service-install.yml is read but not dispatched"]
    assert dispatch_problems(yml.replace(" service-install.yml", " service-install.yml bom.yml")) == ["bom.yml is dispatched but not read"]
    assert dispatch_problems("jobs:\n") != []
    with tempfile.TemporaryDirectory() as d:
        for wf in WORKFLOWS:
            (Path(d) / wf).write_text("on:\n  push:\n" if wf == "service-install.yml" else "on:\n  workflow_dispatch:\n")
        assert dispatch_problems(yml, d) == ["service-install.yml is missing or has no workflow_dispatch trigger"]
        # collect writes that run and its jobs, and OP-10 reads them; without it OP-10 says so (GitHub is faked)
        global gh
        real_gh = gh

        def fake_gh(url, absent=()):
            if "/jobs" in url:
                return {"jobs": [{"name": "install on the Pi OS image", "conclusion": "success"}]}
            if "/compare/" in url:
                return {"status": "identical"}
            wf = url.split("/workflows/")[1].split("/")[0]
            return {"workflow_runs": [] if wf in absent else [
                {"id": wf, "html_url": "u", "status": "completed", "conclusion": "success", "head_sha": "s",
                 "head_branch": "op/s", "created_at": "2026-12-24T01:00:00Z"}]}
        import release_checks as rc
        try:
            for absent in ((), ("service-install.yml",)):
                gh = lambda url, absent=absent: fake_gh(url, absent)   # noqa: E731
                f = Path(d) / "runs.json"
                with contextlib.redirect_stdout(io.StringIO()):
                    collect("s", "op/s", f, since="2026-12-24T00:00:00Z", timeout_min=0, poll_s=0)
                got = json.loads(f.read_text())["runs"]
                why = next(w for k, _, w in rc.order_point([], runs=got, bom_check=0) if k == "OP-10")
                assert ("service-install.yml did not run" in why) == bool(absent), why
                assert absent or got["service-install.yml"]["jobs"] == {"install on the Pi OS image": "success"}, got
        finally:
            gh = real_gh
    # OP-2: all green but not shown on main is not met; --off-main says so and is still not met
    assert op2(green, on_main=True)[0] == MET
    for om in (None, False):
        st, why = op2(green, on_main=om)
        assert st == NOT and "not shown to be on main" in why, why
    st, why = op2(green, on_main=False, off_main=True)
    assert st == NOT and "NOT on main" in why, why
    # OP-3 and OP-4: a manifest that cannot be judged
    for bad in ([], {}, {"instances": [], "parts": {"a": {}}},
                {"totals": {"instances": 2}, "instances": [{"part": "a"}], "parts": {"a": {"kind": "bought", "fidelity": "designed"}}},
                {"totals": {"instances": 1}, "instances": [{"part": "z"}], "parts": {"a": {"kind": "bought", "fidelity": "designed"}}},
                {"totals": {"instances": 1}, "instances": [{"part": "a"}], "parts": {"a": {"kind": "bought"}}}):
        assert op3(bad)[0] == NOT and op4(bad, {"S-001"}, page)[0] == NOT, bad
    with tempfile.TemporaryDirectory() as d:                                           # ... or a page's list that cannot
        c, b = Path(d) / "components.json", Path(d) / "blueprint.json"
        ok = {"components": page[0]}, {"same_part": {"a": ["a-1"]}}
        for cdoc, bdoc in ((*ok,), ({"components": []}, ok[1]), ({}, ok[1]), ([], ok[1]), ({"components": [{}]}, ok[1]), (ok[0], {}), (ok[0], {"same_part": 3})):
            c.write_text(json.dumps(cdoc))
            b.write_text(json.dumps(bdoc))
            want = MET if (cdoc, bdoc) == ok else NOT
            assert op3(whole, read_page(c, b))[0] == want and op4(whole, rows, read_page(c, b))[0] == want, (cdoc, bdoc)
        assert op4(whole, rows, read_page(Path(d) / "absent.json", b))[0] == NOT and op3(None, read_page(c, Path(d) / "absent.json"))[0] == NOT
    assert op3(None)[0] == HAND and op4(None, set())[0] == HAND
    printed_only = {"totals": {"instances": 1}, "instances": [{"part": "c"}],
                    "parts": {"c": {"kind": "printed", "fidelity": "designed"}}}
    assert op3(printed_only)[0] == MET and op4(printed_only, set(), page)[0] == NOT   # 0 of 0 bought is not met
    assert op3({**asm, "parts": {**asm["parts"], "b": {"kind": "bought", "fidelity": "Designed"}}})[0] == NOT
    # OP-5: a coordinate beside a cad reference, a named part without one, or a file that is absent or in another form
    with tempfile.TemporaryDirectory() as d:
        c, b = Path(d) / "components.json", Path(d) / "blueprint.json"
        part = {"id": "mast-column", "position_mm": None, "cad": {"ref": "envelope:mast"}}
        run = {"id": "w-loop", "points_mm": [[1, 2, 3], {"at": [0, 0, 0]}, {"at": [1, 0, 0]}], "cad": {"ref": "instance:chain", "points": [1, 2]}}
        own = {"id": "pump", "position_mm": [1, 2, 3]}
        good, table = {"components": [part, own], "paths": [run]}, {"same_part": {"mast": ["mast-column"]}}
        b.write_text(json.dumps(table))
        for doc, want in ((good, MET),
                          ({**good, "components": [{**part, "position_mm": [0, 0, 0]}, own]}, NOT),                 # typed beside cad's
                          ({**good, "paths": [{**run, "cad": {"ref": "instance:chain"}}]}, NOT),                      # point 0 too is in cad's room
                          ({**good, "components": [{"id": "mast-column", "position_mm": [0, 0, 0]}, own]}, NOT),     # the reference taken off
                          ({"components": [own], "paths": []}, NOT), ({"components": [part]}, NOT), ([], NOT), ({}, NOT)):
            c.write_text(json.dumps(doc))
            assert op5(c, b)[0] == want, doc
        c.write_text(json.dumps(good))
        for text in ('{"stated_twice": {}}', '{"same_part": {}}', '{"same_part": 3}', '{"same_part": ["mast"]}', "not json"):
            b.write_text(text)
            assert op5(c, b)[0] == NOT, text
        assert op5(Path(d) / "absent.json", b)[0] == NOT
    # OP-6: judged only from collide.json's fields; an accepted exception is not a pass
    thread = {"part": "cup: nipple", "meets": "pick_head_plunger", "mm3": 28.9, "owner": "cad", "why": THREAD + ", both drawn as plain cylinders"}
    shapes = {"parts": 24, "interferences": [], "allowed": [thread], "stale": [], "missing": [], "boxes": [], "assumed": {}}
    good = {"drawn_retriever": True, "bought_obstacles": 12, "interferences": [], "accepted": [], "as_bought": shapes}
    assert op6(green, good)[0] == MET and op6(None, good)[0] == HAND
    assert op6(green, None)[0] == NOT and op6(green, [good])[0] == NOT
    for k in good:
        assert op6(green, {f: v for f, v in good.items() if f != k})[0] == NOT, k
    for k, v in (("drawn_retriever", "true"), ("drawn_retriever", 1), ("bought_obstacles", 0),
                 ("bought_obstacles", True), ("bought_obstacles", "12"), ("interferences", {}), ("accepted", None), ("as_bought", None), ("as_bought", []), ("as_bought", {})):
        assert op6(green, {**good, k: v})[0] == NOT, (k, v)
    red = {**green, "demo.yml": {**green["demo.yml"], "jobs": {**green["demo.yml"]["jobs"], "collide": "failure"}}}
    assert op6(red, good)[0] == NOT
    # ... the bought parts at their real shapes (T-0567): a field short or in another form, a hit, a stale entry, a model nowhere
    def six(**change):
        return op6(green, {**good, "as_bought": {**shapes, **change}})
    for k in AS_BOUGHT_FIELDS:
        st, why = op6(green, {**good, "as_bought": {f: v for f, v in shapes.items() if f != k}})
        assert st == NOT and f"as_bought has no {k}" in why, (k, why)
        assert six(**{k: None})[0] == NOT and six(**{k: "x"})[0] == NOT and six(**{k: True})[0] == NOT, k
    hit = {"part": "regulator: body", "meets": "bin_deck_board", "mm3": 9.1, "when": "standing"}
    for change, text in (({"parts": 0}, "as_bought.parts is 0"), ({"interferences": [hit]}, "regulator: body × bin_deck_board"),
                         ({"stale": ["cup / nipple / x"]}, "1 allowed entry that nothing meets any more: cup / nipple / x"),
                         ({"missing": ["model y: no component names it"]}, "1 model that stands nowhere: model y")):
        st, why = six(**change)
        assert st == NOT and text in why, (change, why)
    # ... a misfit an open task owns is an exception, a drawn thread is not; what is not plainly a thread is a misfit
    assert six(allowed=[])[0] == MET and six(allowed=[thread] * 6)[0] == MET
    st, why = six(allowed=[thread, {**hit, "owner": "T-0557", "why": "the button is too wide"}])
    assert st == NOT and "1 known misfit let through" in why and "(owner T-0557)" in why and "cup: nipple" not in why, why
    for row in ({**thread, "owner": "T-0557"}, {**thread, "why": "close enough"}, {**thread, "owner": ""}, {k: v for k, v in thread.items() if k != "owner"}, "junk"):
        assert six(allowed=[row])[0] == NOT, row
    assert f'_THREAD = "{THREAD}' in (ROOT / "simulation" / "blueprint" / "as_bought.py").read_text(), "as_bought.py words a thread otherwise: THREAD follows"
    # ... and what the pass rests on is named, and is no reason by itself
    st, why = six(boxes=["pump", "pi"], assumed={"board": ["every height [assumed]"]})
    assert st == MET and why.endswith("; rests on 2 bought parts still drawn as a box and 1 with an [assumed] size"), why
    assert op6(None, good)[1].endswith("; rests on 0 bought parts still drawn as a box and 0 with an [assumed] size")
    # ... and a long `accepted` list from one exception is counted as one pair (run 48686220295 said "2960")
    rows = [{"envelope": "lift-nut", "part": "tower1", "owner": "T-0190", "move": str(i)} for i in range(2960)]
    st, why = op6(green, {**good, "accepted": rows})
    assert st == NOT and "1 accepted exception in collide.json over 2960 sampled rows" in why, why
    assert "lift-nut × tower1 (owner T-0190)" in why, why
    rows2 = rows[:3] + [{"envelope": "cup", "part": "wall", "move": "x"}, "junk"]
    assert collide_rows("interferences", rows2).startswith("3 interferences in collide.json over 5 sampled rows")
    # OP-10 and the guide pin (T-0329): only `same` with nothing differing leaves the line as it was
    same = {"state": "same", "why": "w", "differs": []}
    for st0 in (MET, NOT, HAND):
        assert with_guide_pin((st0, "x"), same, green) == (st0, "x; w")
        for bad in ({}, [], "same", {"state": "same"}, {**same, "differs": ["a.html: One"]}, {**same, "state": "behind"},
                    {**same, "state": "not checked"}):
            assert with_guide_pin((st0, "x"), bad, green)[0] == NOT, bad
        assert with_guide_pin((st0, "x"), None, green)[0] == NOT
    assert with_guide_pin((MET, "x"), None)[0] == HAND and with_guide_pin((NOT, "x"), None)[0] == NOT
    assert "(a.html)" in with_guide_pin((MET, "x"), {**same, "state": "behind", "differs": ["a.html: One"]}, green)[1]
    for text in ("lanes/fw/guide_pin.py --json guide-pin.json", "--guide-pin guide-pin.json"):
        assert text in yml, f"order-point.yml no longer has `{text}`"
    # OP-7: a "not yet in the blueprint" note in any wording in use, but not one quoted in a dated note (T-0512)
    done, review = {"T-0001": {"status": "done"}}, "## 0. x\n| O-1 | a | T-0001 |\n## 1. y\n"
    def seven(report, digest=""):   # noqa: E306
        return op7(done, review, {"lanes/x/RECORD.md": report}, digest)[0]
    dated = "# Lane report\n\nStatus: Proposed\n\n> **Status note (R-20261229-1125-synthesizer, 2026-12-29).** {}\n\n"
    decision = "## Headline decisions\n\n### 1. A thing\n\nChosen: it.\n\n{}\n\n## Summary\n\nAll is well.\n"
    assert seven(dated.format("Merged.") + decision.format("Shown in the blueprint.")) == MET
    assert op7(done, review, {}, "")[0] == NOT and seven("fine", "The blueprint is behind.") == NOT
    for words in NOTE_CASES:
        wrapped = words.replace(" ", "\n", words.count(" ") // 2)
        for shape in (words, wrapped, f"**{words}**", f"- {words}", f"> {words}", f"| a | {words} |",
                      f"> **Status note (R-20261229-1125-synthesizer, 2026-12-29).** {words}"):
            assert seven(decision.format(shape)) == NOT, shape                       # under a headline decision
        assert seven(dated.format("Merged.\n> " + words) + decision.format("")) == MET, words   # quoted in a dated note
        assert seven(dated.format("Merged.") + f"> {words}\n\n" + decision.format("")) == NOT, words   # an undated one
    for words in ("Not shown. B-002", "the page cannot show a step that passes one part through another",
                  "ADR-0027 is not done as a headline until the blueprint shows it", "What it does not show",
                  "that list is not yet drawn up"):
        assert seven(decision.format(words)) == MET, words
    # a rig's own parts are not the machine's: a row that opens with a bench request, but not one that only names it
    rig = "| [B-002](../../human/bench/B-002-pick-rig.md) rig | five printed parts not drawn yet |"
    assert seven(decision.format(rig)) == MET and seven(decision.format("| The seat | not drawn, waits on B-002 |")) == NOT
    assert seven(decision.format("| B-002 | the pump is not drawn in the blueprint |")) == NOT
    sect = "## What it does not show yet\n\nChecked.\n\n{}\n\n**Details, not headline decisions:**\n\n- The reach belt is not drawn.\n- Wheels.\n"
    head = "**Part of a headline decision:**\n\n"
    for body, want in ((head + "- 13 parts\n  are plain.", NOT), (head + "The pump is plain.", NOT), (head, MET),
                       (head + "- None.", MET), (head + "Nothing left since T-0536.", MET), ("", MET),
                       (head + "- Nothing of this is there.", NOT), ("**Other:**\n\n- The pump.", NOT), ("- The pump.", NOT)):
        assert seven(sect.format(body)) == want, body
    assert seven("### What it does not show yet\n\n- None.\n\n### 2. Next\n\n- Fine.\n") == MET
    # ... and on the demo lane's own report: with its headline list emptied, its details alone never count
    report = (ROOT / "lanes" / "demo" / "RECORD.md").read_text()
    m = re.search(r"(\*\*Part of a headline decision:\*\*\n)(.*?)(?=\n\*\*Details)", report, re.S)
    if m:   # the demo lane may drop the label once nothing stands under it
        assert seven(report[:m.start(2)] + report[m.end(2):]) == MET, not_shown_notes(report[:m.start(2)] + report[m.end(2):])
        assert seven(report[:m.start(2)] + "\n- The pump.\n" + report[m.end(2):]) == NOT
    # OP-13: one exact status in the first six lines, or not met
    for text, want in (("# B\nStatus: requested\n", "requested"), ("Owner: x · Status: passed\n", "passed")):
        assert bench_status(text) == (want, None), text
    for text in ("# B\n", "Status: results in\n", "**Status:** passed\n", "Status: Requested\n",
                 "Status: passed (2026-12-01)\n", "1\n2\n3\n4\n5\n6\nStatus: requested\n",
                 "Status: requested\nStatus: passed\n"):
        assert bench_status(text)[0] is None, text
    with tempfile.TemporaryDirectory() as d:
        assert op13(d)[0] == NOT                                  # an empty human/bench/
        (Path(d) / "B-001-x.md").write_text("# B-001\nStatus: requested\n")
        assert op13(d)[0] == MET
        (Path(d) / "B-002-y.md").write_text("# B-002\nStatus: failed\n")
        assert op13(d)[0] == NOT
        (Path(d) / "B-002-y.md").write_text("# B-002\nStatus: measured\n")
        assert op13(d)[0] == HAND
        (Path(d) / "B-002-y.md").write_text("# B-002\n**Status:** passed\n")
        assert op13(d)[0] == NOT
    out = lines()
    assert [o[0] for o in out] == [f"OP-{i}" for i in range(1, 15)]
    assert all(o[2] in (MET, NOT, HAND) for o in out)
    print("self-test ok")
    return 0


def main(argv):
    if "--test" in argv:
        return self_test()
    if "--collect" in argv:
        i = argv.index("--collect")
        collect(argv[i + 1], argv[i + 2], argv[i + 3], since=argv[i + 4])
        return 0
    runs = sha = asm = collide = on_main_ = guide_pin = None
    if "--runs" in argv:
        doc = json.loads(Path(argv[argv.index("--runs") + 1]).read_text())
        runs, sha, on_main_ = doc["runs"], doc.get("sha"), doc.get("on_main")
    if "--sha" in argv:
        sha = argv[argv.index("--sha") + 1]
    if "--assembly" in argv:
        p = Path(argv[argv.index("--assembly") + 1])
        asm = json.loads(p.read_text()) if p.exists() else None
    if "--collide" in argv:
        p = Path(argv[argv.index("--collide") + 1])
        collide = json.loads(p.read_text()) if p.exists() else None
    if "--guide-pin" in argv:
        p = Path(argv[argv.index("--guide-pin") + 1])
        guide_pin = json.loads(p.read_text()) if p.exists() else None
    out = lines(runs, asm, collide, on_main_, off_main="--off-main" in argv, guide_pin=guide_pin)
    print(render(out, sha))
    if "--json" in argv:
        Path(argv[argv.index("--json") + 1]).write_text(
            json.dumps([dict(zip(("line", "what", "state", "why"), o)) for o in out], indent=1))
    if g2_ticked() and any(st == NOT for *_, st, _ in out):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
